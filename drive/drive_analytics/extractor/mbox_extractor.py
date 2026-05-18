"""Unix mailbox (.mbox) — per-message RFC 822 parsing."""

from __future__ import annotations

import email.policy
import mailbox
from email.parser import BytesParser

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import collect_visible_text, format_headers


class MboxExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            mbox = mailbox.mbox(self.file_path)
            parts: list[str] = []
            parser = BytesParser(policy=email.policy.default)

            max_msgs = int(self.settings.get("mbox_max_messages", 5000))
            for i, message in enumerate(mbox):
                if i >= max_msgs:
                    parts.append(f"[… mailbox truncated after {max_msgs} messages …]")
                    break
                try:
                    raw = message.as_bytes()
                except Exception:
                    try:
                        raw = message.as_string().encode("utf-8", errors="replace")
                    except Exception:
                        raw = str(message).encode("utf-8", errors="replace")
                msg = parser.parsebytes(raw)
                parts.extend(format_headers(msg))
                body_text, attachment_names = collect_visible_text(msg)
                if attachment_names:
                    parts.append("Attachments: " + ", ".join(attachment_names[:100]))
                if body_text:
                    parts.append(body_text)
                parts.append("---")

            mbox.close()
            full_text = "\n".join(parts)
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=0,
                language=self._detect_language(full_text),
                keywords=self._keywords(full_text),
                quality_score=0.0,
            )
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
