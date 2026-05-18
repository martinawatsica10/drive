"""Shared helpers for RFC 822 / MIME email text extraction (Stage-2 content formats)."""

from __future__ import annotations

import email.policy
import re
from email.header import decode_header, make_header
from email.message import Message
from email.parser import BytesParser
from typing import Iterable


def strip_apple_emlx_plist(raw: bytes) -> bytes:
    """
    Apple Mail .emlx files: optional XML plist prefix, then blank line, then RFC 822 bytes.
    """
    text = raw.decode("utf-8", errors="replace")
    if "</plist>" in text:
        idx = text.find("</plist>")
        after = text[idx + len("</plist>") :]
        m = re.search(r"\r?\n\r?\n", after)
        if m:
            return after[m.end() :].encode("utf-8", errors="replace")
    m = re.search(rb"(?:^|\r?\n)(From:|Return-Path:|MIME-Version:|Received:)", raw)
    if m:
        return raw[m.start() :]
    return raw


def message_from_bytes(data: bytes) -> Message:
    return BytesParser(policy=email.policy.default).parsebytes(data)


def _decode_header_value(value: str | None) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return value


def safe_attachment_filename(part: Message) -> str | None:
    """RFC 2047 / encoded-word filenames for indexing."""
    fn = part.get_filename()
    if not fn:
        return None
    return _decode_header_value(fn) or fn


def _should_skip_crypto_or_opaque(part: Message) -> bool:
    """S/MIME signatures and opaque PKCS7 blobs are not human-readable body text."""
    ct = part.get_content_type()
    if ct == "application/pkcs7-signature":
        return True
    if ct == "application/pkcs7-mime":
        sm = (part.get_param("smime-type") or "").lower()
        if sm in ("pkcs7-signature", "enveloped-data"):
            return True
    if ct in ("application/x-pkcs7-signature", "application/pgp-signature"):
        return True
    return False


def _is_attachment_like(part: Message) -> bool:
    """Non-body parts: attachments, TNEF, non-text inline with filename."""
    if _should_skip_crypto_or_opaque(part):
        return True

    ctype = part.get_content_type()
    if ctype.startswith("text/"):
        return False
    if ctype.startswith("message/"):
        return False
    cd = (part.get_content_disposition() or "").lower()
    if cd == "inline" and ctype.startswith("image/"):
        return False
    if cd == "attachment":
        return True
    if part.get_filename():
        if ctype in ("application/ms-tnef", "application/vnd.ms-tnef"):
            return True
        if (part.get_filename() or "").lower() == "winmail.dat":
            return True
        return True
    return False


def enriched_to_text(data: str) -> str:
    """RFC 1896 text/enriched — strip minimal markup tags."""
    if not data:
        return ""
    s = re.sub(r"<nofill>", "\n", data, flags=re.IGNORECASE)
    s = re.sub(r"</nofill>", "\n", s, flags=re.IGNORECASE)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def calendar_body_to_text(raw: str) -> str:
    """
    text/calendar (iCalendar) — extract human-relevant lines (SUMMARY, DESCRIPTION, etc.).
    Unfolds folded lines per RFC 5545.
    """
    if not raw.strip():
        return ""
    lines: list[str] = []
    buf = ""
    for line in raw.replace("\r\n", "\n").split("\n"):
        if line.startswith((" ", "\t")) and buf:
            buf += line[1:]
        else:
            if buf:
                lines.append(buf)
            buf = line
    if buf:
        lines.append(buf)

    keys = (
        "SUMMARY",
        "DESCRIPTION",
        "LOCATION",
        "ORGANIZER",
        "ATTENDEE",
        "DTSTART",
        "DTEND",
        "STATUS",
        "UID",
    )
    out: list[str] = []
    for line in lines:
        u = line.upper()
        for k in keys:
            if u.startswith(k + ":") or u.startswith(k + ";"):
                out.append(line.strip())
                break
    return "\n".join(out)


def rtf_bytes_to_text(data: bytes | str) -> str:
    try:
        from striprtf.striprtf import rtf_to_text

        if isinstance(data, bytes):
            data = data.decode("latin-1", errors="replace")
        return rtf_to_text(str(data))
    except Exception:
        if isinstance(data, bytes):
            return data.decode("utf-8", errors="replace")[:50000]
        return str(data)[:50000]


def _part_to_text(part: Message) -> str:
    ctype = part.get_content_type()
    raw = part.get_content()

    if ctype == "text/plain":
        if isinstance(raw, str):
            return raw
        if isinstance(raw, bytes):
            return raw.decode(part.get_content_charset() or "utf-8", errors="replace")
        return str(raw)

    if ctype == "text/html":
        if isinstance(raw, bytes):
            raw = raw.decode(part.get_content_charset() or "utf-8", errors="replace")
        return html_to_text(raw)

    if ctype == "text/enriched":
        if isinstance(raw, bytes):
            raw = raw.decode(part.get_content_charset() or "utf-8", errors="replace")
        return enriched_to_text(str(raw))

    if ctype == "text/calendar":
        if isinstance(raw, bytes):
            raw = raw.decode(part.get_content_charset() or "utf-8", errors="replace")
        return calendar_body_to_text(str(raw))

    if ctype in ("application/rtf", "text/rtf"):
        if isinstance(raw, str):
            raw = raw.encode("latin-1", errors="replace")
        if isinstance(raw, bytes):
            return rtf_bytes_to_text(raw)
        return rtf_bytes_to_text(bytes(str(raw), "utf-8", errors="replace"))

    return ""


def html_to_text(html: str) -> str:
    """HTML → plain text: drop scripts/styles, then visible text."""
    if not html:
        return ""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "template"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)
    except Exception:
        return html


def collect_visible_text(msg: Message) -> tuple[str, list[str]]:
    """
    Body text plus attachment filenames (for indexing).

    Covers: plain, HTML, enriched, calendar, RTF body parts; nested message/*;
    skips S/MIME signature blobs and typical attachment payloads.
    """
    attachments: list[str] = []
    plains: list[str] = []
    htmls: list[str] = []
    other: list[str] = []

    for part in msg.walk():
        ctype = part.get_content_type()
        if ctype.startswith("multipart/"):
            continue

        if _should_skip_crypto_or_opaque(part):
            continue

        if ctype.startswith("message/") and ctype not in (
            "message/http",
            "message/sip",
            "message/sipfrag",
            "message/external-body",
            "message/partial",
        ):
            try:
                sub = part.get_content()
            except Exception:
                sub = None
            if isinstance(sub, Message):
                t, att = collect_visible_text(sub)
                if t:
                    plains.append(t)
                attachments.extend(att)
            continue

        if _is_attachment_like(part):
            fn = safe_attachment_filename(part)
            if fn:
                attachments.append(fn)
            continue

        if ctype == "text/plain":
            try:
                plains.append(_part_to_text(part))
            except Exception:
                pass
        elif ctype == "text/html":
            try:
                htmls.append(_part_to_text(part))
            except Exception:
                pass
        elif ctype in ("text/enriched", "text/calendar", "application/rtf", "text/rtf"):
            try:
                t = _part_to_text(part)
                if t:
                    other.append(t)
            except Exception:
                pass

    chunks: list[str] = []
    if plains:
        chunks.append("\n\n".join(plains))
    if htmls:
        chunks.append("\n\n".join(htmls))
    if other:
        chunks.append("\n\n".join(other))

    body = "\n\n".join(chunks) if chunks else ""
    return body.strip(), attachments


def format_headers(msg: Message, extra: Iterable[str] | None = None) -> list[str]:
    lines: list[str] = []
    for h in ("Subject", "From", "To", "Cc", "Bcc", "Date", "Reply-To", "Message-ID"):
        v = msg.get(h)
        if v:
            lines.append(f"{h}: {_decode_header_value(v)}")
    if extra:
        for h in extra:
            v = msg.get(h)
            if v:
                lines.append(f"{h}: {_decode_header_value(v)}")
    return lines
