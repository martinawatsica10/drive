"""PowerPoint Open XML (.pptx)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class PptxExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from pptx import Presentation
        except ImportError:
            return ExtractionResult(error="python-pptx is not installed")

        try:
            prs = Presentation(self.file_path)
            parts = []
            for i, slide in enumerate(prs.slides, start=1):
                parts.append(f"## Slide {i}")
                for shape in slide.shapes:
                    if not shape.has_text_frame:
                        continue
                    for para in shape.text_frame.paragraphs:
                        t = para.text
                        if t.strip():
                            parts.append(t)
            full_text = "\n".join(parts)
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=len(prs.slides),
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
