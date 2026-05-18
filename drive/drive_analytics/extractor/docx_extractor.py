from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class DocxExtractor(BaseExtractor):
	def extract(self) -> ExtractionResult:
		try:
			from docx import Document
		except ImportError:
			return ExtractionResult(error="python-docx is not installed")

		try:
			document = Document(self.file_path)
			parts = [p.text for p in document.paragraphs if p.text]
			full_text = "\n".join(parts)
			truncated = self._truncate(full_text)
			return ExtractionResult(
				text=truncated,
				word_count=self._count_words(full_text),
				page_count=0,
				language=self._detect_language(full_text),
				keywords=self._extract_keywords_simple(full_text),
				quality_score=0.0,
			)
		except Exception as e:
			return ExtractionResult(error=str(e))

	def _extract_keywords_simple(self, text: str) -> list[str]:
		from collections import Counter

		words = [w.lower() for w in text.split() if len(w) > 4]
		return [w for w, _ in Counter(words).most_common(10)]
