"""Excel, CSV, and similar tabular formats."""

from __future__ import annotations

import csv
from pathlib import Path

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class SpreadsheetExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        ext = Path(self.file_path).suffix.lower()
        try:
            if ext == ".csv":
                return self._csv()
            if ext in (".xlsx", ".xlsm", ".xltx", ".xltm"):
                return self._xlsx()
            if ext == ".xls":
                return self._xls()
            if ext == ".tsv":
                return self._csv(delimiter="\t")
            return ExtractionResult(error=f"Unsupported spreadsheet extension: {ext}")
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _csv(self, delimiter=None) -> ExtractionResult:
        rows = []
        with open(self.file_path, encoding="utf-8", errors="replace", newline="") as f:
            sample = f.read(4096)
            f.seek(0)
            if not sample.strip():
                return ExtractionResult(
                    text="",
                    word_count=0,
                    page_count=0,
                    language="unknown",
                    keywords=[],
                    quality_score=0.0,
                )
            try:
                dialect = csv.Sniffer().sniff(sample)
            except csv.Error:
                dialect = csv.excel
            if delimiter:
                dialect.delimiter = delimiter
            reader = csv.reader(f, dialect)
            for i, row in enumerate(reader):
                if i > 5000:
                    rows.append("[… truncated …]")
                    break
                rows.append("\t".join(row))
        full_text = "\n".join(rows)
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=self._count_words(full_text),
            page_count=0,
            language=self._detect_language(full_text),
            keywords=self._keywords(full_text),
            quality_score=0.0,
        )

    def _xlsx(self) -> ExtractionResult:
        import openpyxl

        wb = openpyxl.load_workbook(self.file_path, read_only=True, data_only=True)
        sheet_count = len(wb.sheetnames)
        parts = []
        for sheet in wb.worksheets:
            parts.append(f"## {sheet.title}")
            row_count = 0
            for row in sheet.iter_rows(values_only=True):
                if row_count > 10000:
                    parts.append("[… sheet truncated …]")
                    break
                line = "\t".join("" if c is None else str(c) for c in row)
                if line.strip():
                    parts.append(line)
                row_count += 1
        wb.close()
        full_text = "\n".join(parts)
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=self._count_words(full_text),
            page_count=sheet_count,
            language=self._detect_language(full_text),
            keywords=self._keywords(full_text),
            quality_score=0.0,
        )

    def _xls(self) -> ExtractionResult:
        import xlrd

        book = xlrd.open_workbook(self.file_path)
        parts = []
        for si in range(book.nsheets):
            sheet = book.sheet_by_index(si)
            parts.append(f"## {sheet.name}")
            for ri in range(min(sheet.nrows, 10000)):
                row = sheet.row_values(ri)
                line = "\t".join(str(c) for c in row)
                if line.strip():
                    parts.append(line)
        full_text = "\n".join(parts)
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=self._count_words(full_text),
            page_count=book.nsheets,
            language=self._detect_language(full_text),
            keywords=self._keywords(full_text),
            quality_score=0.0,
        )

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
