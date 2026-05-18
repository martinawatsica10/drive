from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class PDFExtractor(BaseExtractor):
	def extract(self) -> ExtractionResult:
		try:
			import pdfplumber
		except ImportError:
			return ExtractionResult(error="pdfplumber is not installed")

		try:
			text_parts: list[str] = []
			page_count = 0
			with pdfplumber.open(self.file_path) as pdf:
				page_count = len(pdf.pages)
				for page in pdf.pages:
					raw = page.extract_text()
					if raw:
						text_parts.append(raw)

			full_text = "\n".join(text_parts)

			if not full_text.strip() and self.settings.get("ocr_enabled"):
				full_text = self._ocr_pdf()

			truncated = self._truncate(full_text)
			return ExtractionResult(
				text=truncated,
				word_count=self._count_words(full_text),
				page_count=page_count,
				language=self._detect_language(full_text),
				keywords=self._extract_keywords(full_text),
				quality_score=self._readability(full_text),
			)
		except Exception as e:
			return ExtractionResult(error=str(e))

	def _ocr_pdf(self) -> str:
		try:
			import os
			import subprocess
			import tempfile

			import pytesseract
			from PIL import Image

			with tempfile.TemporaryDirectory() as tmp:
				subprocess.run(
					["pdftoppm", "-jpeg", "-r", "200", self.file_path, os.path.join(tmp, "page")],
					check=True,
					capture_output=True,
				)
				texts = []
				for img_file in sorted(os.listdir(tmp)):
					img = Image.open(os.path.join(tmp, img_file))
					texts.append(pytesseract.image_to_string(img))
				return "\n".join(texts)
		except Exception:
			return ""

	def _extract_keywords(self, text: str) -> list[str]:
		from collections import Counter

		words = [w.lower() for w in text.split() if len(w) > 4]
		return [w for w, _ in Counter(words).most_common(10)]

	def _readability(self, text: str) -> float:
		try:
			import textstat

			return float(textstat.flesch_reading_ease(text))
		except Exception:
			return 0.0
