"""Rich Text Format (.rtf)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class RtfExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from striprtf.striprtf import rtf_to_text
        except ImportError:
            return ExtractionResult(error="striprtf is not installed")

        try:
            with open(self.file_path, encoding="utf-8", errors="ignore") as f:
                raw = f.read()
            full_text = rtf_to_text(raw)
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
