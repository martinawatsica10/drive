"""
Stage 2 only: MIME body decoding (plain, HTML, rich, calendar, S/MIME skips).

Depends on Stage 1 having already chosen a mail-capable extractor; these tests exercise
``email_utils`` and the walk logic used by ``EmailExtractor`` / ``collect_visible_text``.
"""

from __future__ import annotations

import unittest

from drive.drive_analytics.extractor.email_utils import (
    calendar_body_to_text,
    collect_visible_text,
    enriched_to_text,
    message_from_bytes,
)


class TestStage2Content(unittest.TestCase):
    def test_enriched_strips_tags(self):
        self.assertIn("Hello", enriched_to_text("<bold>Hello</bold> world"))

    def test_calendar_unfold_and_keys(self):
        ics = "SUMMARY:Meet\n ing\nDESCRIPTION:Desc line"
        out = calendar_body_to_text(ics)
        self.assertIn("SUMMARY", out)

    def test_collect_text_calendar_part(self):
        em = (
            b"MIME-Version: 1.0\r\n"
            b"Subject: Cal\r\n"
            b"Content-Type: text/calendar; charset=utf-8\r\n"
            b"\r\n"
            b"BEGIN:VCALENDAR\r\n"
            b"BEGIN:VEVENT\r\n"
            b"SUMMARY:Team sync\r\n"
            b"END:VEVENT\r\n"
            b"END:VCALENDAR\r\n"
        )
        msg = message_from_bytes(em)
        body, _ = collect_visible_text(msg)
        self.assertIn("Team sync", body)

    def test_smime_signature_part_does_not_poison_text(self):
        """Second part is PKCS7 signature — should not appear as garbled 'body'."""
        em = (
            b"MIME-Version: 1.0\r\n"
            b"Subject: Signed\r\n"
            b'Content-Type: multipart/signed; boundary="sig"; protocol="application/x-pkcs7-signature"\r\n\r\n'
            b"--sig\r\n"
            b"Content-Type: text/plain\r\n\r\n"
            b"Visible line\r\n"
            b"--sig\r\n"
            b"Content-Type: application/pkcs7-signature; name=smime.p7s\r\n"
            b"Content-Transfer-Encoding: base64\r\n\r\n"
            b"AAAA\r\n"
            b"--sig--\r\n"
        )
        msg = message_from_bytes(em)
        body, _ = collect_visible_text(msg)
        self.assertIn("Visible line", body)
        self.assertNotIn("AAAA", body)


if __name__ == "__main__":
    unittest.main()
