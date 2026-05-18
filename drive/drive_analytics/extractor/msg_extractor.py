"""Microsoft Outlook .msg (extract-msg)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import html_to_text


class MsgExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            import extract_msg
        except ImportError:
            return ExtractionResult(error="extract-msg is not installed")

        try:
            m = extract_msg.Message(self.file_path)
            parts: list[str] = []
            for attr in ("subject", "sender", "to", "cc", "date"):
                val = getattr(m, attr, None)
                if val:
                    parts.append(f"{attr}: {val}")

            att_names: list[str] = []
            try:
                for att in getattr(m, "attachments", []) or []:
                    fn = getattr(att, "longFilename", None) or getattr(att, "name", None)
                    if fn:
                        att_names.append(str(fn))
            except Exception:
                pass
            if att_names:
                parts.append("Attachments: " + ", ".join(att_names[:200]))
                if len(att_names) > 200:
                    parts.append(f"[… {len(att_names) - 200} more …]")

            plain = getattr(m, "body", None)
            html = getattr(m, "htmlBody", None)
            rtf = getattr(m, "rtfBody", None)

            content = None
            if plain:
                content = str(plain)
            elif html:
                content = html_to_text(str(html))
            elif rtf:
                try:
                    from striprtf.striprtf import rtf_to_text

                    r = rtf
                    if isinstance(r, bytes):
                        r = r.decode("latin-1", errors="replace")
                    content = rtf_to_text(str(r))
                except Exception:
                    content = str(rtf)[:50000] if rtf else None

            if content:
                parts.append("")
                parts.append(str(content))

            try:
                m.close()
            except Exception:
                pass

            if html and not plain:
                msg_format = "html"
            elif rtf and not plain and not html:
                msg_format = "rtf"
            else:
                msg_format = "plain"

            full_text = "\n".join(parts)
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=0,
                language=self._detect_language(full_text),
                keywords=self._keywords(full_text),
                quality_score=0.0,
                metadata={
                    "attachment_count": len(att_names),
                    "msg_format": msg_format,
                },
            )
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
