"""Audio files: tags / metadata (no transcription)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class AudioMetadataExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        try:
            from mutagen import File as MutagenFile
        except ImportError:
            return ExtractionResult(error="mutagen is not installed")

        try:
            audio = MutagenFile(self.file_path)
            if audio is None:
                return ExtractionResult(
                    text="[Audio file — format not recognised]",
                    word_count=0,
                    page_count=0,
                    language="unknown",
                    keywords=[],
                    quality_score=0.0,
                )
            lines = []
            try:
                for k in sorted(audio.keys()):
                    lines.append(f"{k}: {audio[k]}")
            except Exception:
                if getattr(audio, "tags", None):
                    for k, v in sorted(audio.tags.items()):
                        lines.append(f"{k}: {v}")
                else:
                    lines.append(str(audio))
            if hasattr(audio, "info") and audio.info and hasattr(audio.info, "length"):
                lines.append(f"duration_seconds: {audio.info.length:.2f}")
            full_text = "\n".join(lines) if lines else "[Audio file — no tags]"
            truncated = self._truncate(full_text)
            return ExtractionResult(
                text=truncated,
                word_count=self._count_words(full_text),
                page_count=0,
                language="unknown",
                keywords=[],
                quality_score=0.0,
            )
        except Exception as e:
            return ExtractionResult(error=str(e))
