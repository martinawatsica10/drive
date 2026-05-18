"""Video containers — placeholder text (no frame decode / transcript in this pipeline)."""

from __future__ import annotations

from drive.drive_analytics.extractor.base import BaseExtractor, ExtractionResult


class VideoStubExtractor(BaseExtractor):
    def extract(self) -> ExtractionResult:
        return ExtractionResult(
            text="[Video file — transcription and keyframe analysis are not enabled in this build]",
            word_count=0,
            page_count=0,
            language="unknown",
            keywords=[],
            quality_score=0.0,
            metadata={"media_type": "video"},
        )
