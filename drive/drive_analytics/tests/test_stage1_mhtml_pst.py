"""MHTML and PST/OST extractor tests (no Frappe site required)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from drive.drive_analytics.extractor import get_extractor
from drive.drive_analytics.extractor.mhtml_extractor import MhtmlExtractor, extract_mhtml_message
from drive.drive_analytics.extractor.email_utils import message_from_bytes
from drive.drive_analytics.extractor.pst_extractor import PstExtractor, _find_readpst


class TestMhtml(unittest.TestCase):
    def test_multipart_related_prefers_start(self):
        raw = (
            b"MIME-Version: 1.0\r\n"
            b'Content-Type: multipart/related; boundary="b1"; type="text/html"; start="<a@b>"\r\n'
            b"\r\n"
            b"--b1\r\n"
            b"Content-Type: text/html; charset=utf-8\r\n"
            b"Content-ID: <a@b>\r\n"
            b"\r\n"
            b"<html><body>Primary root</body></html>\r\n"
            b"--b1\r\n"
            b"Content-Type: text/html; charset=utf-8\r\n"
            b"Content-ID: <other>\r\n"
            b"\r\n"
            b"<html><body>Secondary</body></html>\r\n"
            b"--b1--\r\n"
        )
        msg = message_from_bytes(raw)
        body, _ = extract_mhtml_message(msg)
        self.assertIn("Primary root", body)
        self.assertIn("Secondary", body)

    def test_get_extractor_mhtml_extension(self):
        raw = b"<html><body>Z</body></html>"
        with tempfile.NamedTemporaryFile(suffix=".mhtml", delete=False) as f:
            p = f.name
            f.write(raw)
        try:
            ex = get_extractor("text/html", p, {}, filename="page.mhtml")
            self.assertIsInstance(ex, MhtmlExtractor)
        finally:
            Path(p).unlink(missing_ok=True)

    def test_mhtml_extractor_fallback_html(self):
        raw = b"<html><head><title>T</title></head><body><p>Plain fallback</p></body></html>"
        with tempfile.NamedTemporaryFile(suffix=".mhtml", delete=False) as f:
            p = f.name
            f.write(raw)
        try:
            ex = MhtmlExtractor(p, {"max_text_length": 50000, "default_language": "en"})
            r = ex.extract()
            self.assertIsNone(r.error)
            self.assertIn("Plain fallback", r.text)
            # BytesParser may treat bare HTML as a one-part message (no raw_html fallback).
        finally:
            Path(p).unlink(missing_ok=True)


class TestPst(unittest.TestCase):
    def test_readpst_missing_message(self):
        if _find_readpst():
            self.skipTest("readpst present; use integration test with a real PST")
        with tempfile.NamedTemporaryFile(suffix=".pst", delete=False) as f:
            p = f.name
            f.write(b"not a real pst")
        try:
            ex = PstExtractor(p, {})
            r = ex.extract()
            self.assertIsNotNone(r.error)
            self.assertIn("readpst", r.error.lower())
        finally:
            Path(p).unlink(missing_ok=True)

    def test_get_extractor_pst_routes_before_msg_mime(self):
        """`.pst` must win over application/vnd.ms-outlook (shared MIME with MSG)."""
        with tempfile.NamedTemporaryFile(suffix=".pst", delete=False) as f:
            p = f.name
            f.write(b"dummy")
        try:
            ex = get_extractor("application/vnd.ms-outlook", p, {}, filename="backup.pst")
            self.assertIsInstance(ex, PstExtractor)
        finally:
            Path(p).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
