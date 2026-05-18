"""OpenDocument Text (.odt) and Spreadsheet (.ods) via odfpy."""

from __future__ import annotations

from pathlib import Path

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class OdfExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from odf.opendocument import load
            from odf import teletype
            from odf.text import P
            from odf.table import Table, TableRow, TableCell  # noqa: F401
        except ImportError:
            return ExtractionResult(error="odfpy is not installed")

        ext = Path(self.file_path).suffix.lower()
        try:
            doc = load(self.file_path)
            parts: list[str] = []

            if ext == ".odt":
                for p in doc.getElementsByType(P):
                    t = teletype.extractText(p)
                    if t.strip():
                        parts.append(t)
            else:
                for table in doc.getElementsByType(Table):
                    for row in table.getElementsByType(TableRow):
                        cells = []
                        for cell in row.getElementsByType(TableCell):
                            cells.append(teletype.extractText(cell).strip())
                        line = "\t".join(cells)
                        if line.strip():
                            parts.append(line)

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
