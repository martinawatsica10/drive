"""Microsoft Outlook PST / OST — requires the ``readpst`` binary (pst-utils / libpst)."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import collect_visible_text, format_headers, message_from_bytes


def _find_readpst() -> str | None:
    return shutil.which("readpst")


class PstExtractor(BaseExtractor):
    """
    Extracts email bodies by shelling out to ``readpst -e`` (per-message ``.eml`` files).

    OST support depends on the installed ``readpst`` build; many real-world OST files are
    only fully handled by Outlook sync tools — we surface a clear error when conversion fails.
    """

    def extract(self) -> ExtractionResult:
        readpst = _find_readpst()
        if not readpst:
            return ExtractionResult(
                error=(
                    "PST/OST extraction needs the readpst utility. "
                    "Install the package that provides it (e.g. pst-utils on Debian/Ubuntu), "
                    "then ensure it is on PATH for the bench worker."
                ),
            )

        max_bytes = int(self.settings.get("pst_max_file_bytes", 500_000_000))
        try:
            st = Path(self.file_path).stat()
            if st.st_size > max_bytes:
                return ExtractionResult(
                    error=f"PST/OST file exceeds pst_max_file_bytes ({max_bytes}).",
                )
        except OSError as e:
            return ExtractionResult(error=str(e))

        timeout = int(self.settings.get("pst_readpst_timeout_sec", 3600))
        max_messages = int(self.settings.get("pst_max_messages", 5000))

        with tempfile.TemporaryDirectory(prefix="drive_pst_") as tmp:
            tmpdir = Path(tmp)
            proc = subprocess.run(
                [readpst, "-e", "-o", str(tmpdir), self.file_path],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if proc.returncode != 0:
                err = (proc.stderr or proc.stdout or "").strip()
                hint = (
                    "readpst failed (exit %s). OST files may be unsupported or encrypted."
                    % proc.returncode
                )
                return ExtractionResult(error=f"{hint} {err}"[:2000])

            eml_paths = sorted(tmpdir.rglob("*.eml"))
            if not eml_paths:
                eml_paths = sorted(
                    p
                    for p in tmpdir.rglob("*")
                    if p.is_file() and not p.name.startswith(".")
                )

            if not eml_paths:
                return ExtractionResult(
                    error="readpst produced no extractable messages. File may be empty or unsupported.",
                )

            chunks: list[str] = []
            n = 0
            total_files = len(eml_paths)
            for p in eml_paths:
                if n >= max_messages:
                    break
                try:
                    raw = p.read_bytes()
                except OSError:
                    continue
                try:
                    msg = message_from_bytes(raw)
                except Exception:
                    continue
                hdr = "\n".join(format_headers(msg))
                body, att = collect_visible_text(msg)
                block = "\n\n".join(x for x in (hdr, body) if x and x.strip())
                if att:
                    block += "\n\nAttachments: " + ", ".join(att)
                if block.strip():
                    chunks.append(block.strip())
                    n += 1

            if not chunks:
                return ExtractionResult(
                    error="readpst ran but no message text could be parsed from output files.",
                )

            full = "\n\n---\n\n".join(chunks)
            full = self._truncate(full)
            return ExtractionResult(
                text=full,
                word_count=self._count_words(full),
                language=self._detect_language(full),
                keywords=self._keywords(full),
                metadata={
                    "format": "pst_ost",
                    "message_count": n,
                    "readpst_truncated": total_files > n,
                    "readpst_stderr_tail": (proc.stderr or "")[-500:] if proc.stderr else "",
                },
            )

    def _keywords(self, text: str) -> list[str]:
        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
