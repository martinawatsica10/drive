from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ExtractionResult:
	text: str = ""
	word_count: int = 0
	page_count: int = 0
	language: str = "unknown"
	keywords: list[str] = field(default_factory=list)
	quality_score: float = 0.0
	metadata: dict[str, Any] = field(default_factory=dict)
	error: Optional[str] = None


class BaseExtractor(ABC):
	def __init__(self, file_path: str, settings: dict):
		self.file_path = file_path
		self.settings = settings

	@abstractmethod
	def extract(self) -> ExtractionResult:
		...

	def _truncate(self, text: str) -> str:
		max_len = int(self.settings.get("max_text_length", 50000))
		return text[:max_len] if len(text) > max_len else text

	def _count_words(self, text: str) -> int:
		return len(text.split())

	def _detect_language(self, text: str) -> str:
		if not text.strip():
			return "unknown"
		try:
			from langdetect import detect

			return detect(text[:2000])
		except Exception:
			return self.settings.get("default_language") or "unknown"
