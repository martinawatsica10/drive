"""
Stage-1 container sniffing: classify email-related file bytes without trusting extension/MIME alone.

Used to route generic ``application/octet-stream``, mislabeled ``text/html``, and ambiguous names
to the correct extractor (MHTML, TNEF, PST/OST PFF).
"""

from __future__ import annotations

import re
from enum import Enum


class EmailContainerKind(str, Enum):
    UNKNOWN = "unknown"
    MHTML = "mhtml"
    TNEF = "tnef"
    PFF = "pff"  # PST/OST Personal Folder File (libpst / libpff family)
    RFC822 = "rfc822"


TNEF_SIGNATURE_LE = (0x223E9F78).to_bytes(4, "little")  # tnefparse TNEF.TNEF_SIGNATURE


def peek_file_head(file_path: str, max_bytes: int = 65536) -> bytes:
    """Read up to ``max_bytes`` from the start of the file (best-effort)."""
    try:
        with open(file_path, "rb") as f:
            return f.read(max_bytes)
    except OSError:
        return b""


def sniff_email_container(head: bytes) -> EmailContainerKind:
    """
    Classify leading bytes. Order matters: TNEF and PFF have distinct magic; MHTML is heuristic.
    """
    if len(head) < 4:
        return EmailContainerKind.UNKNOWN

    if head[:4] == TNEF_SIGNATURE_LE:
        return EmailContainerKind.TNEF

    if _looks_like_pff(head):
        return EmailContainerKind.PFF

    if _looks_like_mhtml(head):
        return EmailContainerKind.MHTML

    if _looks_like_rfc822(head):
        return EmailContainerKind.RFC822

    return EmailContainerKind.UNKNOWN


def _looks_like_pff(head: bytes) -> bool:
    """
    PFF (Outlook PST/OST) — signatures used by libpst/readpst (ANSI-style first bytes).

    Unicode PST without this prefix is not sniffed; rely on ``.pst`` / ``.ost`` extension.
    """
    if len(head) < 4:
        return False
    sig4 = head[:4]
    if sig4 in (b"!BDN", b"!BDR"):
        return True
    return False


def _looks_like_mhtml(head: bytes) -> bool:
    """
    MHTML / MIME HTML archive: ``multipart/related`` + ``text/html`` in headers, or ``x-mhtml``.
    """
    if len(head) < 32:
        return False
    try:
        chunk = head[:8192].decode("ascii", errors="ignore").lower()
    except Exception:
        chunk = ""

    if "content-type:" not in chunk:
        return False
    if "multipart/related" in chunk and "text/html" in chunk:
        return True
    if "application/x-mhtml" in chunk:
        return True
    if "multipart/related" in chunk and "type=" in chunk and "html" in chunk:
        return True
    return False


def _looks_like_rfc822(head: bytes) -> bool:
    """
    RFC 822 / MIME message headers at file start (conservative score to limit false positives).

    Stage 1 only: used when extension/MIME are inconclusive to route to ``EmailExtractor``.
    """
    if len(head) < 32:
        return False
    try:
        chunk = head[:8192].decode("utf-8", errors="replace")
    except Exception:
        return False
    lower = chunk.lower()
    score = 0
    if "mime-version:" in lower:
        score += 2
    if "received:" in lower:
        score += 1
    if "return-path:" in lower:
        score += 1
    if "subject:" in lower:
        score += 1
    if re.search(r"^from:\s", lower, re.MULTILINE):
        score += 1
    if re.search(r"^message-id:\s", lower, re.MULTILINE):
        score += 1
    if re.search(r"^date:\s", lower, re.MULTILINE):
        score += 1
    if score >= 2:
        return True
    if "subject:" in lower and re.search(r"^from:\s", lower, re.MULTILINE):
        return True
    if re.match(
        r"^\s*from\s+[^\s]+\s+(mon|tue|wed|thu|fri|sat|sun)",
        lower[:300],
    ):
        return True
    return False
