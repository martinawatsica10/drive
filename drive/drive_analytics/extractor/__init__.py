from __future__ import annotations

from pathlib import Path

from drive.drive_analytics.extractor.archive_extractor import ArchiveExtractor
from drive.drive_analytics.extractor.audio_metadata_extractor import AudioMetadataExtractor
from drive.drive_analytics.extractor.base import BaseExtractor
from drive.drive_analytics.extractor.docx_extractor import DocxExtractor
from drive.drive_analytics.extractor.email_extractor import EmailExtractor
from drive.drive_analytics.extractor.email_sniff import EmailContainerKind, peek_file_head, sniff_email_container
from drive.drive_analytics.extractor.image_extractor import ImageExtractor
from drive.drive_analytics.extractor.mbox_extractor import MboxExtractor
from drive.drive_analytics.extractor.mhtml_extractor import MhtmlExtractor
from drive.drive_analytics.extractor.msg_extractor import MsgExtractor
from drive.drive_analytics.extractor.odf_extractor import OdfExtractor
from drive.drive_analytics.extractor.pdf_extractor import PDFExtractor
from drive.drive_analytics.extractor.pptx_extractor import PptxExtractor
from drive.drive_analytics.extractor.pst_extractor import PstExtractor
from drive.drive_analytics.extractor.rtf_extractor import RtfExtractor
from drive.drive_analytics.extractor.spreadsheet_extractor import SpreadsheetExtractor
from drive.drive_analytics.extractor.text_extractor import TextExtractor
from drive.drive_analytics.extractor.tnef_extractor import TnefExtractor
from drive.drive_analytics.extractor.video_stub_extractor import VideoStubExtractor

EXTRACTOR_MAP: dict[str, type[BaseExtractor]] = {
    "application/pdf": PDFExtractor,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": DocxExtractor,
    "application/msword": DocxExtractor,
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": SpreadsheetExtractor,
    "application/vnd.ms-excel": SpreadsheetExtractor,
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": PptxExtractor,
    "application/vnd.ms-powerpoint": PptxExtractor,
    "text/csv": SpreadsheetExtractor,
    "text/tab-separated-values": SpreadsheetExtractor,
    "application/vnd.oasis.opendocument.text": OdfExtractor,
    "application/vnd.oasis.opendocument.spreadsheet": OdfExtractor,
    "message/rfc822": EmailExtractor,
    "message/news": EmailExtractor,
    "message/global": EmailExtractor,
    "application/mbox": MboxExtractor,
    "application/vnd.apple.mail.emlx": EmailExtractor,
    "application/vnd.ms-outlook": MsgExtractor,
    "application/x-ole-storage": MsgExtractor,
    "application/ms-tnef": TnefExtractor,
    "application/vnd.ms-tnef": TnefExtractor,
    "application/rtf": RtfExtractor,
    "text/rtf": RtfExtractor,
    "application/zip": ArchiveExtractor,
    "application/x-zip-compressed": ArchiveExtractor,
    "application/x-tar": ArchiveExtractor,
    "application/gzip": ArchiveExtractor,
    "application/x-gzip": ArchiveExtractor,
    "application/x-bzip2": ArchiveExtractor,
    "application/x-mhtml": MhtmlExtractor,
    "text/html": TextExtractor,
    "text/markdown": TextExtractor,
    "text/xml": TextExtractor,
    "application/xml": TextExtractor,
    "application/json": TextExtractor,
    "text/plain": TextExtractor,
    "text/vtt": TextExtractor,
    "text/calendar": TextExtractor,
    "application/yaml": TextExtractor,
    "text/yaml": TextExtractor,
    "text/x-yaml": TextExtractor,
    "image/svg+xml": TextExtractor,
}

EXTENSION_MAP: dict[str, type[BaseExtractor]] = {
    ".pdf": PDFExtractor,
    ".docx": DocxExtractor,
    ".doc": DocxExtractor,
    ".xlsx": SpreadsheetExtractor,
    ".xlsm": SpreadsheetExtractor,
    ".xltx": SpreadsheetExtractor,
    ".xltm": SpreadsheetExtractor,
    ".xls": SpreadsheetExtractor,
    ".csv": SpreadsheetExtractor,
    ".tsv": SpreadsheetExtractor,
    ".ods": OdfExtractor,
    ".odt": OdfExtractor,
    ".pptx": PptxExtractor,
    ".potx": PptxExtractor,
    ".ppsx": PptxExtractor,
    ".eml": EmailExtractor,
    ".emlx": EmailExtractor,
    ".msg": MsgExtractor,
    ".mbox": MboxExtractor,
    ".png": ImageExtractor,
    ".jpg": ImageExtractor,
    ".jpeg": ImageExtractor,
    ".gif": ImageExtractor,
    ".webp": ImageExtractor,
    ".bmp": ImageExtractor,
    ".tif": ImageExtractor,
    ".tiff": ImageExtractor,
    ".ico": ImageExtractor,
    ".svg": TextExtractor,
    ".rtf": RtfExtractor,
    ".zip": ArchiveExtractor,
    ".tar": ArchiveExtractor,
    ".tgz": ArchiveExtractor,
    ".tbz2": ArchiveExtractor,
    ".gz": ArchiveExtractor,
    ".txt": TextExtractor,
    ".log": TextExtractor,
    ".md": TextExtractor,
    ".py": TextExtractor,
    ".js": TextExtractor,
    ".ts": TextExtractor,
    ".json": TextExtractor,
    ".xml": TextExtractor,
    ".mht": MhtmlExtractor,
    ".mhtml": MhtmlExtractor,
    ".pst": PstExtractor,
    ".ost": PstExtractor,
    ".html": TextExtractor,
    ".htm": TextExtractor,
    ".css": TextExtractor,
    ".yml": TextExtractor,
    ".yaml": TextExtractor,
}


def _normalize_mime(mime_type: str) -> str:
    if not mime_type:
        return ""
    return mime_type.split(";")[0].strip().lower()


def _resolve_filename(filename: str | None, file_path: str) -> str:
    if filename:
        return filename
    return Path(file_path).name


def _extension_key(name: str) -> str:
    nl = name.lower()
    if nl.endswith(".tar.gz") or nl.endswith(".tgz"):
        return ".tgz"
    if nl.endswith(".tar.bz2") or nl.endswith(".tbz2"):
        return ".tbz2"
    return Path(name).suffix.lower()


def _is_generic_mime(mime_type: str) -> bool:
    return mime_type in ("", "application/octet-stream", "binary/octet-stream", "application/x-msdownload")


def _message_subtype_is_email(mt: str) -> bool:
    sub = mt.split("/", 1)[-1] if "/" in mt else ""
    return sub not in ("http", "sip", "sipfrag", "external-body", "partial")


def _resolve_extractor_class(mt: str, ext: str, name: str) -> type[BaseExtractor] | None:
    if Path(name).name.lower() == "winmail.dat":
        return TnefExtractor
    if ext in (".mht", ".mhtml"):
        return MhtmlExtractor
    if ext in (".pst", ".ost"):
        return PstExtractor

    cls: type[BaseExtractor] | None = None

    if not _is_generic_mime(mt):
        cls = EXTRACTOR_MAP.get(mt)
        if cls is None and mt.startswith("message/") and _message_subtype_is_email(mt):
            cls = EmailExtractor
        elif cls is None and mt.startswith("text/"):
            cls = TextExtractor
        elif cls is None and mt.startswith("image/") and mt != "image/svg+xml":
            cls = ImageExtractor
        elif cls is None and mt.startswith("audio/"):
            cls = AudioMetadataExtractor
        elif cls is None and mt.startswith("video/"):
            cls = VideoStubExtractor

    if cls is None:
        cls = EXTENSION_MAP.get(ext)

    if cls is None and _is_generic_mime(mt):
        cls = EXTENSION_MAP.get(ext)

    if cls is None and mt.startswith("message/") and _message_subtype_is_email(mt):
        cls = EmailExtractor

    if cls is None and mt.startswith("text/"):
        cls = TextExtractor

    return cls


def _class_from_sniff(head: bytes) -> type[BaseExtractor] | None:
    """When extension/MIME are inconclusive, infer container from leading bytes (Stage 1 only)."""
    kind = sniff_email_container(head)
    if kind == EmailContainerKind.MHTML:
        return MhtmlExtractor
    if kind == EmailContainerKind.TNEF:
        return TnefExtractor
    if kind == EmailContainerKind.PFF:
        return PstExtractor
    if kind == EmailContainerKind.RFC822:
        return EmailExtractor
    return None


def _needs_peek_for_override(
    mt: str,
    ext: str,
    name: str,
    cls: type[BaseExtractor] | None,
) -> bool:
    """Whether to read file head for Stage-1 sniff overrides."""
    if cls is None:
        return True
    if cls is TextExtractor and (ext in (".html", ".htm") or mt == "text/html"):
        return True
    if not _is_generic_mime(mt):
        return False
    base = Path(name).name.lower()
    if base == "winmail.dat":
        return False
    if ext in (".pst", ".ost", ".mht", ".mhtml", ".eml", ".emlx", ".msg", ".mbox"):
        return False
    if ext in (".bin", ".dat", ".tmp", ""):
        return True
    return False


def _apply_sniff_overrides(
    cls: type[BaseExtractor],
    mt: str,
    ext: str,
    name: str,
    head: bytes,
) -> type[BaseExtractor]:
    """Refine extractor after reading leading bytes (Stage 1)."""
    kind = sniff_email_container(head)
    if cls is TextExtractor and kind == EmailContainerKind.MHTML:
        return MhtmlExtractor
    if cls is not TnefExtractor and kind == EmailContainerKind.TNEF:
        if Path(name).name.lower() != "winmail.dat":
            return TnefExtractor
    if cls is not PstExtractor and kind == EmailContainerKind.PFF:
        if ext not in (".pst", ".ost"):
            return PstExtractor
    return cls


def get_extractor(
    mime_type: str,
    file_path: str,
    settings: dict,
    filename: str | None = None,
) -> BaseExtractor | None:
    """
    Resolve MIME type and optional filename extension to an extractor.
    Extension is used when MIME is missing or generic (e.g. application/octet-stream).
    Stage 1 (containers): sniff may choose MHTML, TNEF, PFF, or RFC 822 mail when routing is ambiguous.
    Stage 2 (body text) runs inside the chosen extractor via ``email_utils`` — never before Stage 1 resolves.
    """
    mt = _normalize_mime(mime_type)
    name = _resolve_filename(filename, file_path)
    ext = _extension_key(name)

    cls = _resolve_extractor_class(mt, ext, name)

    if _needs_peek_for_override(mt, ext, name, cls):
        head = peek_file_head(file_path)
        if cls is None:
            cls = _class_from_sniff(head)
        elif cls is not None:
            cls = _apply_sniff_overrides(cls, mt, ext, name, head)

    if cls is None:
        return None
    return cls(file_path, settings)
