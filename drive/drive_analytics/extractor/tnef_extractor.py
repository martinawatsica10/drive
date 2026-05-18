"""Microsoft TNEF (winmail.dat) — tnefparse."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import html_to_text


class TnefExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from tnefparse import TNEF
        except ImportError:
            return ExtractionResult(error="tnefparse is not installed")

        try:
            with open(self.file_path, "rb") as f:
                data = f.read()
            tnef = TNEF(data)
            parts: list[str] = ["TNEF (Transport Neutral Encapsulation Format)"]

            if tnef.body:
                parts.append(str(tnef.body))
            if tnef.htmlbody:
                parts.append(html_to_text(str(tnef.htmlbody)))
            rtf = tnef.rtfbody
            if rtf:
                try:
                    from striprtf.striprtf import rtf_to_text

                    if isinstance(rtf, bytes):
                        rtf = rtf.decode("latin-1", errors="replace")
                    parts.append(rtf_to_text(rtf))
                except Exception:
                    parts.append(str(rtf)[:20000])

            names = []
            for att in tnef.attachments or []:
                try:
                    names.append(att.long_filename())
                except Exception:
                    if getattr(att, "name", None):
                        names.append(att.name)
            if names:
                parts.append("Embedded files: " + ", ".join(names))

            full_text = "\n\n".join(parts)
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=0,
                language=self._detect_language(full_text),
                keywords=self._keywords(full_text),
                quality_score=0.0,
                metadata={"tnef_attachment_count": len(names)},
            )
        except ValueError as e:
            if "Wrong TNEF signature" in str(e):
                return ExtractionResult(error="Not a valid TNEF stream")
            return ExtractionResult(error=str(e))
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
