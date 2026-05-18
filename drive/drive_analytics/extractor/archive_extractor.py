"""ZIP / TAR / compressed archives: list entries (searchable index)."""

from __future__ import annotations

import gzip
import tarfile
import zipfile
from pathlib import Path

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class ArchiveExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        ext = Path(self.file_path).suffix.lower()
        path_lower = self.file_path.lower()
        try:
            if tarfile.is_tarfile(self.file_path):
                return self._tar()
            if ext == ".zip" or zipfile.is_zipfile(self.file_path):
                return self._zip()
            if ext == ".gz" and not path_lower.endswith((".tar.gz", ".tgz")):
                return self._gzip_text()
            return ExtractionResult(error=f"Unsupported archive type: {ext}")
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _zip(self) -> ExtractionResult:
        lines = ["ZIP archive contents:"]
        with zipfile.ZipFile(self.file_path, "r") as zf:
            names = zf.namelist()
        for name in names[:20000]:
            lines.append(name)
        if len(names) > 20000:
            lines.append("[… truncated …]")
        full_text = "\n".join(lines)
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=len(lines),
            page_count=0,
            language="unknown",
            keywords=[],
            quality_score=0.0,
            metadata={"entry_count": min(len(names), 20000)},
        )

    def _tar(self) -> ExtractionResult:
        lines = ["TAR archive contents:"]
        with tarfile.open(self.file_path, "r:*") as tf:
            members = tf.getmembers()
            for m in members[:20000]:
                lines.append(m.name)
            if len(members) > 20000:
                lines.append("[… truncated …]")
        full_text = "\n".join(lines)
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=len(lines),
            page_count=0,
            language="unknown",
            keywords=[],
            quality_score=0.0,
        )

    def _gzip_text(self) -> ExtractionResult:
        with gzip.open(self.file_path, "rb") as f:
            raw = f.read(2_000_000)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("latin-1", errors="replace")
        full_text = f"GZIP text preview:\n{text}"
        truncated = self._truncate(full_text)
        return ExtractionResult(
            text=truncated,
            word_count=self._count_words(text),
            page_count=0,
            language=self._detect_language(text),
            keywords=[],
            quality_score=0.0,
        )
