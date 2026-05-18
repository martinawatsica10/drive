from __future__ import annotations

MIME_TO_CATEGORY: dict[str, tuple[str, str]] = {
    "application/pdf": ("Document", "PDF"),
    "application/msword": ("Document", "Word Document"),
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ("Document", "Word Document"),
    "application/vnd.ms-excel": ("Spreadsheet", "Excel"),
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ("Spreadsheet", "Excel"),
    "application/vnd.oasis.opendocument.spreadsheet": ("Spreadsheet", "ODS"),
    "text/csv": ("Spreadsheet", "CSV"),
    "text/tab-separated-values": ("Spreadsheet", "TSV"),
    "application/vnd.ms-powerpoint": ("Presentation", "PowerPoint"),
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": ("Presentation", "PowerPoint"),
    "application/vnd.oasis.opendocument.text": ("Document", "ODT"),
    "image/jpeg": ("Image", "JPEG"),
    "image/png": ("Image", "PNG"),
    "image/gif": ("Image", "GIF"),
    "image/webp": ("Image", "WebP"),
    "image/svg+xml": ("Image", "SVG"),
    "image/tiff": ("Image", "TIFF"),
    "image/bmp": ("Image", "BMP"),
    "audio/mpeg": ("Audio", "MP3"),
    "audio/wav": ("Audio", "WAV"),
    "audio/flac": ("Audio", "FLAC"),
    "audio/ogg": ("Audio", "OGG"),
    "audio/mp4": ("Audio", "M4A"),
    "audio/x-m4a": ("Audio", "M4A"),
    "video/mp4": ("Video", "MP4"),
    "video/webm": ("Video", "WebM"),
    "video/quicktime": ("Video", "MOV"),
    "text/plain": ("Text", "Plain Text"),
    "text/html": ("Text", "HTML"),
    "text/markdown": ("Text", "Markdown"),
    "text/xml": ("Data", "XML"),
    "application/json": ("Data", "JSON"),
    "application/xml": ("Data", "XML"),
    "application/x-mhtml": ("Email", "MHTML"),
    "text/calendar": ("Email", "Calendar"),
    "message/rfc822": ("Email", "RFC 822"),
    "message/news": ("Email", "Usenet"),
    "message/global": ("Email", "Global"),
    "application/vnd.ms-outlook": ("Email", "Outlook MSG"),
    "application/mbox": ("Email", "Mbox"),
    "application/vnd.apple.mail.emlx": ("Email", "Apple EMLX"),
    "application/ms-tnef": ("Email", "TNEF"),
    "application/vnd.ms-tnef": ("Email", "TNEF"),
    "application/rtf": ("Document", "RTF"),
    "text/rtf": ("Document", "RTF"),
    "application/zip": ("Archive", "ZIP"),
    "application/x-tar": ("Archive", "TAR"),
    "application/gzip": ("Archive", "GZIP"),
    "application/x-bzip2": ("Archive", "BZIP2"),
}


def classify_by_mime(mime_type: str) -> tuple[str, str]:
    if not mime_type:
        return ("Other", "Unknown")
    base = mime_type.split(";")[0].strip().lower()
    if base in MIME_TO_CATEGORY:
        return MIME_TO_CATEGORY[base]
    if base.startswith("message/"):
        return ("Email", base.split("/", 1)[-1].upper())
    if base.startswith("image/"):
        return ("Image", base.split("/", 1)[-1].upper())
    if base.startswith("audio/"):
        return ("Audio", base.split("/", 1)[-1].upper())
    if base.startswith("video/"):
        return ("Video", base.split("/", 1)[-1].upper())
    if base.startswith("text/"):
        return ("Text", base.split("/", 1)[-1].upper())
    return MIME_TO_CATEGORY.get(base, ("Other", "Unknown"))
