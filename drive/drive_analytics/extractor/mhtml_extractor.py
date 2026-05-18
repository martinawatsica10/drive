"""MHTML / web archive (.mht, .mhtml) — multipart/related with embedded resources (RFC 2557)."""

from __future__ import annotations

from collections import Counter
from email.message import Message

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult
from drive.drive_analytics.extractor.email_utils import (
    collect_visible_text,
    format_headers,
    html_to_text,
    message_from_bytes,
)


def _normalize_cid(cid: str | None) -> str:
    if not cid:
        return ""
    return cid.strip().strip("<>")


def _direct_subparts(msg: Message) -> list[Message]:
    pl = msg.get_payload()
    if not isinstance(pl, list):
        return []
    out: list[Message] = []
    for p in pl:
        if isinstance(p, Message):
            out.append(p)
    return out


def _extract_multipart_related(msg: Message) -> tuple[str, list[str]]:
    """
    Prefer the root HTML part (Content-Type start=… → Content-ID), then add other text.
    Avoid duplicating every text/html chunk when the archive has one main document + inline assets.
    """
    start = _normalize_cid(msg.get_param("start"))
    parts = _direct_subparts(msg)
    by_cid: dict[str, Message] = {}
    html_parts: list[Message] = []
    plain_parts: list[Message] = []
    attachment_names: list[str] = []

    for part in parts:
        cid = _normalize_cid(part.get("Content-ID"))
        if cid:
            by_cid[cid] = part
        ct = part.get_content_type()
        if ct == "text/html":
            html_parts.append(part)
        elif ct == "text/plain":
            plain_parts.append(part)
        elif part.get_content_disposition() == "attachment" and part.get_filename():
            fn = part.get_filename()
            if fn:
                attachment_names.append(fn)

    primary: Message | None = None
    if start and start in by_cid:
        cand = by_cid[start]
        if cand.get_content_type() == "text/html":
            primary = cand
    if primary is None and html_parts:
        primary = html_parts[0]

    text_chunks: list[str] = []
    if primary is not None:
        try:
            raw = primary.get_content()
            if isinstance(raw, bytes):
                raw = raw.decode(primary.get_content_charset() or "utf-8", errors="replace")
            text_chunks.append(html_to_text(raw))
        except Exception:
            pass

    for p in plain_parts:
        try:
            raw = p.get_content()
            if isinstance(raw, bytes):
                raw = raw.decode(p.get_content_charset() or "utf-8", errors="replace")
            elif not isinstance(raw, str):
                raw = str(raw)
            text_chunks.append(raw)
        except Exception:
            continue

    # Secondary HTML parts (e.g. no start= and multiple HTML blobs): add only if not already covered
    for hp in html_parts:
        if hp is primary:
            continue
        try:
            raw = hp.get_content()
            if isinstance(raw, bytes):
                raw = raw.decode(hp.get_content_charset() or "utf-8", errors="replace")
            text_chunks.append(html_to_text(raw))
        except Exception:
            continue

    body = "\n\n".join(t for t in text_chunks if t and str(t).strip())
    return body.strip(), attachment_names


def _find_nested_multipart_related(msg: Message, depth: int = 0) -> Message | None:
    """Locate multipart/related anywhere under multipart/mixed (etc.), up to depth limit."""
    if depth > 24:
        return None
    if msg.get_content_type() == "multipart/related":
        return msg
    pl = msg.get_payload()
    if not isinstance(pl, list):
        return None
    for p in pl:
        if isinstance(p, Message):
            if p.get_content_type() == "multipart/related":
                return p
            found = _find_nested_multipart_related(p, depth + 1)
            if found is not None:
                return found
    return None


def extract_mhtml_message(msg: Message) -> tuple[str, list[str]]:
    """Dispatch: multipart/related uses targeted extraction; else reuse email visible-text walk."""
    ct = msg.get_content_type()
    if ct == "multipart/related":
        body, att = _extract_multipart_related(msg)
        if body:
            return body, att
    nested = _find_nested_multipart_related(msg)
    if nested is not None:
        body, att = _extract_multipart_related(nested)
        if body:
            return body, att
    if ct.startswith("multipart/"):
        body, att = collect_visible_text(msg)
        if body:
            return body, att
    if ct == "text/html":
        try:
            raw = msg.get_content()
            if isinstance(raw, bytes):
                raw = raw.decode(msg.get_content_charset() or "utf-8", errors="replace")
            return html_to_text(raw).strip(), []
        except Exception:
            return "", []
    body, att = collect_visible_text(msg)
    return body, att


class MhtmlExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            with open(self.file_path, "rb") as f:
                raw = f.read()
        except OSError as e:
            return ExtractionResult(error=str(e))

        msg: Message | None = None
        try:
            msg = message_from_bytes(raw)
        except Exception:
            msg = None

        if msg is not None:
            parts: list[str] = []
            hdr_lines = format_headers(msg)
            if hdr_lines:
                parts.append("\n".join(hdr_lines))
            body, att_names = extract_mhtml_message(msg)
            if att_names:
                parts.append("Attachments: " + ", ".join(att_names))
            if body:
                parts.append(body)
            full = "\n\n".join(p for p in parts if p)
            if full.strip():
                t = self._truncate(full)
                return ExtractionResult(
                    text=t,
                    word_count=self._count_words(t),
                    language=self._detect_language(t),
                    keywords=self._keywords(t),
                    metadata={
                        "format": "mhtml",
                        "attachment_names": att_names,
                    },
                )

        # Fallback: whole file looks like HTML (non-MIME save or broken boundary)
        try:
            text = raw.decode("utf-8", errors="replace")
        except Exception:
            text = ""

        if "<html" in text.lower() or "<body" in text.lower() or "<head" in text.lower():
            body = html_to_text(text)
            body = self._truncate(body.strip())
            if body:
                return ExtractionResult(
                    text=body,
                    word_count=self._count_words(body),
                    language=self._detect_language(body),
                    keywords=self._keywords(body),
                    metadata={"format": "mhtml", "fallback": "raw_html"},
                )

        return ExtractionResult(
            error="Could not parse MHTML: expected MIME multipart/related or HTML content.",
        )

    def _keywords(self, text: str) -> list[str]:
        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
