"""Verification tests for email extraction (no Frappe site required)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from drive.drive_analytics.extractor.email_extractor import EmailExtractor
from drive.drive_analytics.extractor.email_utils import (
    collect_visible_text,
    message_from_bytes,
    strip_apple_emlx_plist,
)
from drive.drive_analytics.extractor import get_extractor


class TestEmailFormats(unittest.TestCase):
    def test_simple_rfc822_body(self):
        raw = (
            b"From: a@example.com\r\n"
            b"To: b@example.com\r\n"
            b"Subject: Hello\r\n"
            b"MIME-Version: 1.0\r\n"
            b"Content-Type: text/plain; charset=utf-8\r\n"
            b"\r\n"
            b"Plain body content here.\r\n"
        )
        msg = message_from_bytes(raw)
        body, att = collect_visible_text(msg)
        self.assertIn("Plain body", body)
        self.assertEqual(att, [])

    def test_multipart_alternative(self):
        raw = b"""From: x@y.com
To: z@y.com
Subject: T
MIME-Version: 1.0
Content-Type: multipart/alternative; boundary="bnd"

--bnd
Content-Type: text/plain; charset=utf-8

Line one
--bnd
Content-Type: text/html; charset=utf-8

<p>Para</p>
--bnd--
"""
        msg = message_from_bytes(raw)
        body, _ = collect_visible_text(msg)
        self.assertIn("Line one", body)
        self.assertIn("Para", body)

    def test_emlx_plist_strip(self):
        plist = b'<?xml version="1.0"?><plist><dict></dict></plist>\n\n'
        rfc = (
            b"From: a@b.com\r\nSubject: S\r\nMIME-Version: 1.0\r\n"
            b"Content-Type: text/plain\r\n\r\nBody\r\n"
        )
        out = strip_apple_emlx_plist(plist + rfc)
        self.assertIn(b"From:", out)
        self.assertIn(b"Body", out)

    def test_extractor_get_winmail(self):
        with tempfile.NamedTemporaryFile(suffix=".dat", delete=False) as f:
            p = f.name
            f.write(b"not tnef")
        try:
            ex = get_extractor("application/octet-stream", p, {}, filename="winmail.dat")
            self.assertIsNotNone(ex)
            from drive.drive_analytics.extractor.tnef_extractor import TnefExtractor

            self.assertIsInstance(ex, TnefExtractor)
        finally:
            Path(p).unlink(missing_ok=True)

    def test_email_extractor_file(self):
        raw = (
            b"From: a@example.com\r\n"
            b"Subject: T\r\n"
            b"Content-Type: text/plain; charset=utf-8\r\n"
            b"\r\n"
            b"Hello world\r\n"
        )
        with tempfile.NamedTemporaryFile(suffix=".eml", delete=False) as f:
            p = f.name
            f.write(raw)
        try:
            ex = EmailExtractor(p, {"max_text_length": 50000, "default_language": "en"})
            r = ex.extract()
            self.assertIsNone(r.error)
            self.assertIn("Hello world", r.text)
        finally:
            Path(p).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
