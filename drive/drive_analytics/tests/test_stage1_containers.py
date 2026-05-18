"""
Stage 1 only: container detection and extractor routing.

Do not add Stage 2 (body decoding) tests here — see ``test_stage2_email_content.py``.
Run order: unittest discovers ``test_stage1_*`` before ``test_stage2_*`` alphabetically.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from drive.drive_analytics.extractor import get_extractor
from drive.drive_analytics.extractor.email_sniff import EmailContainerKind, sniff_email_container
from drive.drive_analytics.extractor.email_extractor import EmailExtractor
from drive.drive_analytics.extractor.mhtml_extractor import MhtmlExtractor
from drive.drive_analytics.extractor.pst_extractor import PstExtractor
from drive.drive_analytics.extractor.tnef_extractor import TnefExtractor


class TestStage1Sniff(unittest.TestCase):
    def test_sniff_tnef_magic(self):
        sig = (0x223E9F78).to_bytes(4, "little") + b"\x00" * 20
        self.assertEqual(sniff_email_container(sig), EmailContainerKind.TNEF)

    def test_sniff_pff_magic(self):
        self.assertEqual(sniff_email_container(b"!BDN" + b"\x00" * 100), EmailContainerKind.PFF)
        self.assertEqual(sniff_email_container(b"!BDR" + b"\x00" * 100), EmailContainerKind.PFF)

    def test_sniff_mhtml_headers(self):
        h = (
            b"MIME-Version: 1.0\r\n"
            b'Content-Type: multipart/related; boundary="x"; type="text/html"\r\n\r\n'
        )
        self.assertEqual(sniff_email_container(h + b"--x--"), EmailContainerKind.MHTML)

    def test_sniff_rfc822_minimal_headers(self):
        em = (
            b"MIME-Version: 1.0\r\n"
            b"Subject: Hello\r\n"
            b"To: a@b.com\r\n"
            b"Content-Type: text/plain; charset=utf-8\r\n\r\n"
            b"Body\r\n"
        )
        self.assertEqual(sniff_email_container(em), EmailContainerKind.RFC822)

    def test_html_mislabeled_as_text_html_routes_mhtml(self):
        raw = (
            b"MIME-Version: 1.0\r\n"
            b'Content-Type: multipart/related; boundary="b"; type="text/html"\r\n\r\n'
            b"--b\r\nContent-Type: text/html\r\n\r\n<p>x</p>\r\n--b--\r\n"
        )
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False) as f:
            p = f.name
            f.write(raw)
        try:
            ex = get_extractor("text/html", p, {}, filename="saved.html")
            self.assertIsInstance(ex, MhtmlExtractor)
        finally:
            Path(p).unlink(missing_ok=True)

    def test_octet_stream_tnef_routes(self):
        sig = (0x223E9F78).to_bytes(4, "little") + b"\x00" * 40
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            p = f.name
            f.write(sig)
        try:
            ex = get_extractor("application/octet-stream", p, {}, filename="attach.bin")
            self.assertIsInstance(ex, TnefExtractor)
        finally:
            Path(p).unlink(missing_ok=True)

    def test_octet_stream_pff_routes(self):
        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
            p = f.name
            f.write(b"!BDN" + b"\x00" * 200)
        try:
            ex = get_extractor("application/octet-stream", p, {}, filename="data.bin")
            self.assertIsInstance(ex, PstExtractor)
        finally:
            Path(p).unlink(missing_ok=True)

    def test_extensionless_rfc822_routes_email(self):
        em = (
            b"MIME-Version: 1.0\r\n"
            b"Subject: No extension\r\n"
            b"From: x@y.com\r\n"
            b"Content-Type: text/plain\r\n\r\n"
            b"Visible\r\n"
        )
        with tempfile.NamedTemporaryFile(delete=False) as f:
            p = f.name
            f.write(em)
        try:
            ex = get_extractor("application/octet-stream", p, {}, filename="unnamed")
            self.assertIsInstance(ex, EmailExtractor)
        finally:
            Path(p).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
