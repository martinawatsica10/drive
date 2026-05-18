"""RFC 822 email messages (.eml, Apple .emlx, message/*)."""

from __future__ import annotations

from pathlib import Path

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import (
    collect_visible_text,
    format_headers,
    message_from_bytes,
    strip_apple_emlx_plist,
)


class EmailExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            raw = Path(self.file_path).read_bytes()
            if self.file_path.lower().endswith(".emlx"):
                raw = strip_apple_emlx_plist(raw)
            msg = message_from_bytes(raw)

            parts: list[str] = format_headers(msg)
            body_text, attachment_names = collect_visible_text(msg)
            if attachment_names:
                parts.append("")
                parts.append("Attachments: " + ", ".join(attachment_names[:200]))
                if len(attachment_names) > 200:
                    parts.append(f"[… {len(attachment_names) - 200} more …]")
            if body_text:
                parts.append("")
                parts.append(body_text)

            full_text = "\n".join(parts)
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=0,
                language=self._detect_language(full_text),
                keywords=self._keywords(full_text),
                quality_score=0.0,
                metadata={"attachment_count": len(attachment_names)},
            )
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
