"""Whitelist API for Drive File Analysis (Phase 1)."""

from __future__ import annotations

import frappe
from frappe import _

from drive.api.permissions import user_has_permission
from drive.drive_analytics.jobs import _compute_global_stats, refresh_analytics_cache


def drive_file_analysis_has_permission(doc, ptype, user):
    if not user:
        user = frappe.session.user
    if user == "Administrator":
        return True
    if ptype not in ("read", "print", "export", "select"):
        return False
    df = doc.get("drive_file") if isinstance(doc, dict) else doc.drive_file
    if not df:
        return False
    return bool(user_has_permission(df, "read", user))


@frappe.whitelist()
def get_analytics_summary():
    cache = frappe.cache()
    cached = cache.get_value("drive_analytics_global")
    if cached:
        return cached
    stats = _compute_global_stats()
    cache.set_value("drive_analytics_global", stats, expires_in_sec=3600)
    return stats


@frappe.whitelist()
def get_file_analysis(drive_file: str):
    if not user_has_permission(drive_file, "read"):
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    row = frappe.db.get_value(
        "Drive File Analysis",
        {"drive_file": drive_file},
        ["*"],
        as_dict=True,
    )
    return row or {}


@frappe.whitelist()
def get_category_tree():
    rows = frappe.db.sql(
        """
        SELECT file_category, sub_category, COUNT(name) AS file_count
        FROM `tabDrive File Analysis`
        WHERE extraction_status = 'done'
        GROUP BY file_category, sub_category
        ORDER BY file_count DESC
        """,
        as_dict=True,
    )
    tree = {}
    for row in rows:
        cat = row.file_category or "Other"
        sub = row.sub_category or "Unknown"
        tree.setdefault(cat, {"count": 0, "children": {}})
        tree[cat]["count"] += row.file_count
        tree[cat]["children"][sub] = row.file_count
    return tree


@frappe.whitelist()
def search_file_content(query: str, category: str | None = None, language: str | None = None, page: int = 1):
    if not query or len(query.strip()) < 2:
        frappe.throw(_("Search query too short"))

    filters: list = [
        ["Drive File Analysis", "extraction_status", "=", "done"],
        ["Drive File Analysis", "extracted_text", "like", f"%{query}%"],
    ]
    if category:
        filters.append(["Drive File Analysis", "file_category", "=", category])
    if language:
        filters.append(["Drive File Analysis", "language", "=", language])

    results = frappe.get_list(
        "Drive File Analysis",
        filters=filters,
        fields=["drive_file", "file_category", "sub_category", "language", "word_count", "keywords", "extracted_on"],
        page_length=20,
        start=(int(page) - 1) * 20,
    )
    for r in results:
        r["title"] = frappe.db.get_value("Drive File", r.drive_file, "title")
    return results


@frappe.whitelist()
def get_duplicates():
    return frappe.db.sql(
        """
        SELECT a.drive_file as duplicate_entity,
               e1.title as duplicate_name,
               a.duplicate_of as original_entity,
               e2.title as original_name,
               a.content_hash,
               a.file_category
        FROM `tabDrive File Analysis` a
        INNER JOIN `tabDrive File` e1 ON e1.name = a.drive_file
        INNER JOIN `tabDrive File` e2 ON e2.name = a.duplicate_of
        WHERE a.is_duplicate = 1
        ORDER BY a.file_category, a.content_hash
        """,
        as_dict=True,
    )


@frappe.whitelist()
def trigger_manual_extraction(drive_file: str):
    if "Drive Admin" not in frappe.get_roles() and frappe.session.user != "Administrator":
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    if not user_has_permission(drive_file, "read"):
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    frappe.enqueue(
        "drive.drive_analytics.jobs.run_extraction",
        queue="long",
        timeout=300,
        drive_file_name=drive_file,
    )
    return {"status": "queued", "drive_file": drive_file}


@frappe.whitelist()
def get_language_distribution():
    return frappe.db.sql(
        """
        SELECT language, COUNT(name) as count
        FROM `tabDrive File Analysis`
        WHERE extraction_status = 'done' AND IFNULL(language,'') != ''
        GROUP BY language
        ORDER BY count DESC
        LIMIT 20
        """,
        as_dict=True,
    )


@frappe.whitelist()
def get_timeline(days: int = 30):
    return frappe.db.sql(
        """
        SELECT DATE(extracted_on) as date,
               COUNT(*) as files_processed,
               SUM(word_count) as total_words
        FROM `tabDrive File Analysis`
        WHERE extracted_on >= DATE_SUB(NOW(), INTERVAL %(days)s DAY)
        GROUP BY DATE(extracted_on)
        ORDER BY date ASC
        """,
        {"days": int(days)},
        as_dict=True,
    )


@frappe.whitelist()
def refresh_analytics_summary_cache():
    frappe.only_for("System Manager")
    refresh_analytics_cache()
    return {"status": "ok"}
