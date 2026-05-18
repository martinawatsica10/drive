"""Raster images: metadata and optional OCR (Tesseract)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class ImageExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from PIL import Image, ImageOps
        except ImportError:
            return ExtractionResult(error="Pillow is not installed")

        try:
            with Image.open(self.file_path) as im:
                im = ImageOps.exif_transpose(im)
                w, h = im.size
                fmt = im.format or "unknown"
                mode = im.mode
            meta_lines = [
                f"Image format: {fmt}",
                f"Dimensions: {w} x {h} pixels",
                f"Mode: {mode}",
            ]
            ocr_text = ""
            if self.settings.get("ocr_enabled"):
                ocr_text = self._ocr_image()
            full_text = "\n".join(meta_lines)
            if ocr_text:
                full_text = full_text + "\n\n--- OCR ---\n" + ocr_text
            truncated = self._truncate(full_text)
            base_lang = self._detect_language(ocr_text) if ocr_text else "unknown"
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(ocr_text) if ocr_text else 0,
                page_count=1,
                language=base_lang,
                keywords=self._keywords(ocr_text) if ocr_text else [],
                quality_score=0.0,
                metadata={"width": w, "height": h, "format": fmt},
            )
        except Exception as e:
            return ExtractionResult(error=str(e))

    def _ocr_image(self) -> str:
        try:
            import pytesseract
            from PIL import Image, ImageOps

            with Image.open(self.file_path) as im:
                im = ImageOps.exif_transpose(im)
                if im.mode not in ("RGB", "L"):
                    im = im.convert("RGB")
                return pytesseract.image_to_string(im) or ""
        except Exception:
            return ""

    def _keywords(self, text: str) -> list[str]:
        from collections import Counter

        words = [w.lower() for w in text.split() if len(w) > 4]
        return [w for w, _ in Counter(words).most_common(10)]
