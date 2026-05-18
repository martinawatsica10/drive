"""Resolve a readable path for analysis (local disk or temporary download from S3)."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import frappe

from drive.utils.files import FileManager


def resolve_path_for_analysis(drive_file) -> tuple[str | None, callable]:
    """
    Return (path, cleanup) where cleanup() removes temp files if any.
    drive_file: Drive File Document or dict with path, team, title, is_group, is_link, document, mime_type.
    """
    if isinstance(drive_file, dict):
        doc = frappe._dict(drive_file)
    else:
        doc = drive_file

    if doc.is_group or doc.is_link or doc.document or doc.get("mime_type") == "frappe/slides":
        return None, lambda: None

    path = doc.path
    if not path:
        return None, lambda: None

    fm = FileManager()

    if not fm.s3_enabled:
        full = fm.site_folder / path
        if not full.exists():
            return None, lambda: None
        return str(full), lambda: None

    suffix = Path(doc.title or "file").suffix or ""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp_path = tmp.name
    tmp.close()
    try:
        fm.conn.download_file(fm.get_bucket(doc.team), str(path), tmp_path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    return tmp_path, lambda: _safe_unlink(tmp_path)


def _safe_unlink(p: str):
    try:
        os.unlink(p)
    except OSError:
        pass
