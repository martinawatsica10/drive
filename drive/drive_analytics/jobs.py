"""Background jobs and Drive File hooks for analytics."""

from __future__ import annotations

import hashlib
import time

import frappe
from frappe.utils import now_datetime

from drive.drive_analytics.classifier.keyword_classifier import classify_by_rules
from drive.drive_analytics.classifier.mime_classifier import classify_by_mime
from drive.drive_analytics.extractor import get_extractor
from drive.drive_analytics.extractor.base import ExtractionResult
from drive.drive_analytics.paths import resolve_path_for_analysis


def _should_analyze(doc) -> bool:
    if doc.is_group or doc.is_link or not doc.path:
        return False
    if doc.document or doc.get("mime_type") == "frappe/slides":
        return False
    if not doc.get("is_active", 1):
        return False
    return True


def schedule_extraction(doc, method=None):
    settings = frappe.get_single("Drive Analytics Settings")
    if not settings.enable_auto_extraction:
        return
    if not _should_analyze(doc):
        return
    frappe.enqueue(
        "drive.drive_analytics.jobs.run_extraction",
        queue="long",
        job_name=f"drive_analytics:{doc.name}",
        timeout=300,
        drive_file_name=doc.name,
    )


def schedule_extraction_on_update(doc, method=None):
    if not _should_analyze(doc):
        return
    if not (
        doc.has_value_changed("path")
        or doc.has_value_changed("mime_type")
        or doc.has_value_changed("file_size")
    ):
        return
    schedule_extraction(doc, method)


def cleanup_analysis(doc, method=None):
    frappe.db.delete("Drive File Analysis", {"drive_file": doc.name})


def run_extraction(drive_file_name: str):
    cleanup = lambda: None
    try:
        if not frappe.db.exists("Drive File", drive_file_name):
            return
        entity = frappe.get_doc("Drive File", drive_file_name)

        settings = frappe.get_single("Drive Analytics Settings")

        if not _should_analyze(entity):
            _upsert_skipped(drive_file_name, "Not a downloadable file for analysis")
            frappe.db.commit()
            return

        path, cleanup = resolve_path_for_analysis(entity)
        if not path:
            _upsert_skipped(drive_file_name, "Could not resolve file path")
            frappe.db.commit()
            return

        _upsert_status(drive_file_name, "processing")
        frappe.db.commit()

        start = time.time()
        mime_type = entity.mime_type or ""
        extract_settings = {
            "max_text_length": int(settings.max_text_length or 50000),
            "ocr_enabled": bool(settings.ocr_enabled),
            "default_language": settings.default_language or "en",
            "mbox_max_messages": int(getattr(settings, "mbox_max_messages", None) or 5000),
            "pst_max_file_bytes": int(getattr(settings, "pst_max_file_bytes", None) or 500_000_000),
            "pst_readpst_timeout_sec": int(getattr(settings, "pst_readpst_timeout_sec", None) or 3600),
            "pst_max_messages": int(getattr(settings, "pst_max_messages", None) or 5000),
        }

        with open(path, "rb") as f:
            content_hash = hashlib.sha256(f.read()).hexdigest()

        extractor = get_extractor(
            mime_type,
            path,
            extract_settings,
            filename=entity.title or "",
        )
        extraction: ExtractionResult | None = extractor.extract() if extractor else None

        category, sub_category = classify_by_mime(mime_type)
        if extraction and not extraction.error:
            rule_result = classify_by_rules(
                extraction,
                mime_type,
                entity.title or "",
                file_size=int(entity.file_size or 0),
            )
            if rule_result.get("category"):
                category = rule_result["category"]
                sub_category = rule_result.get("sub_category") or sub_category

        is_dup, dup_of = _check_duplicate(content_hash, drive_file_name, settings)

        elapsed = round(time.time() - start, 2)

        analysis_data: dict = {
            "doctype": "Drive File Analysis",
            "drive_file": drive_file_name,
            "mime_type": mime_type,
            "file_category": category,
            "sub_category": sub_category,
            "content_hash": content_hash,
            "is_duplicate": 1 if is_dup else 0,
            "duplicate_of": dup_of if is_dup else None,
            "extraction_status": "done",
            "processing_time": elapsed,
            "extracted_on": now_datetime(),
            "extraction_error": "",
        }

        if extraction:
            if extraction.error:
                analysis_data["extraction_error"] = extraction.error
            else:
                analysis_data.update(
                    {
                        "extracted_text": extraction.text,
                        "word_count": extraction.word_count,
                        "page_count": extraction.page_count,
                        "language": extraction.language,
                        "keywords": ", ".join(extraction.keywords),
                        "quality_score": extraction.quality_score,
                    }
                )

        _save_analysis(drive_file_name, analysis_data)
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Drive Extraction Error")
        _upsert_status(drive_file_name, "failed", str(e))
        frappe.db.commit()
    finally:
        cleanup()


def _upsert_skipped(drive_file_name: str, reason: str):
    data = {
        "doctype": "Drive File Analysis",
        "drive_file": drive_file_name,
        "extraction_status": "skipped",
        "extraction_error": reason,
    }
    _save_analysis(drive_file_name, data)


def _upsert_status(drive_file_name, status, error=None):
    existing = frappe.db.exists("Drive File Analysis", {"drive_file": drive_file_name})
    payload = {
        "extraction_status": status,
        "extraction_error": error or "",
    }
    if existing:
        frappe.db.set_value("Drive File Analysis", drive_file_name, payload)
    else:
        frappe.get_doc(
            {
                "doctype": "Drive File Analysis",
                "drive_file": drive_file_name,
                **payload,
            }
        ).insert(ignore_permissions=True)


def _save_analysis(drive_file_name: str, data: dict):
    existing = frappe.db.exists("Drive File Analysis", {"drive_file": drive_file_name})
    if existing:
        doc = frappe.get_doc("Drive File Analysis", drive_file_name)
        doc.update(data)
        doc.save(ignore_permissions=True)
    else:
        frappe.get_doc(data).insert(ignore_permissions=True)


def _check_duplicate(content_hash: str, drive_file_name: str, settings) -> tuple[bool, str | None]:
    if not settings.enable_duplicate_detection:
        return False, None
    if not content_hash:
        return False, None
    original = frappe.db.sql(
        """
        SELECT drive_file FROM `tabDrive File Analysis`
        WHERE content_hash = %s AND drive_file != %s
        ORDER BY creation ASC
        LIMIT 1
        """,
        (content_hash, drive_file_name),
    )
    if not original:
        return False, None
    return True, original[0][0]


def retry_failed_extractions():
    batch = int(frappe.db.get_single_value("Drive Analytics Settings", "extraction_batch_size") or 20)
    failed = frappe.get_all(
        "Drive File Analysis",
        filters={"extraction_status": "failed"},
        pluck="drive_file",
        limit=batch,
    )
    for name in failed:
        frappe.enqueue(
            "drive.drive_analytics.jobs.run_extraction",
            queue="long",
            job_name=f"drive_analytics_retry:{name}",
            timeout=300,
            drive_file_name=name,
        )


def refresh_analytics_cache():
    cache = frappe.cache()
    stats = _compute_global_stats()
    cache.set_value("drive_analytics_global", stats, expires_in_sec=86400)


def _compute_global_stats():
    by_cat = frappe.db.sql(
        """
        SELECT file_category AS file_category, COUNT(name) AS count
        FROM `tabDrive File Analysis`
        WHERE IFNULL(file_category,'') != ''
        GROUP BY file_category
        """,
        as_dict=True,
    )
    by_lang = frappe.db.sql(
        """
        SELECT language AS language, COUNT(name) AS count
        FROM `tabDrive File Analysis`
        WHERE IFNULL(language,'') not in ('', 'unknown')
        GROUP BY language
        """,
        as_dict=True,
    )
    lang_count = frappe.db.sql(
        "SELECT COUNT(DISTINCT language) FROM `tabDrive File Analysis` WHERE IFNULL(language,'') not in ('', 'unknown')"
    )[0][0]
    return {
        "total_files": frappe.db.count("Drive File Analysis"),
        "by_category": {r.file_category: r.count for r in by_cat if r.get("file_category")},
        "by_language": {r.language: r.count for r in by_lang if r.get("language")},
        "language_count": int(lang_count or 0),
        "duplicate_count": frappe.db.count("Drive File Analysis", {"is_duplicate": 1}),
        "failed_count": frappe.db.count("Drive File Analysis", {"extraction_status": "failed"}),
    }


def run_duplicate_detection():
    if not frappe.db.get_single_value("Drive Analytics Settings", "enable_duplicate_detection"):
        return
    rows = frappe.db.sql(
        """
        SELECT content_hash, GROUP_CONCAT(name ORDER BY creation ASC) as names
        FROM `tabDrive File Analysis`
        WHERE IFNULL(content_hash,'') != '' AND extraction_status = 'done'
        GROUP BY content_hash
        HAVING COUNT(*) > 1
        """,
        as_dict=True,
    )
    for row in rows:
        names = row.names.split(",")
        first = names[0]
        original_file = frappe.db.get_value("Drive File Analysis", first, "drive_file")
        for name in names[1:]:
            frappe.db.set_value(
                "Drive File Analysis",
                name,
                {"is_duplicate": 1, "duplicate_of": original_file},
            )
    frappe.db.commit()


def purge_old_analysis():
    pass


def rebuild_search_index():
    frappe.enqueue(
        "frappe.utils.global_search.rebuild_for_doctype",
        doctype="Drive File Analysis",
    )
