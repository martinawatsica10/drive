from __future__ import annotations

import re

import frappe

from drive.drive_analytics.extractor.base import ExtractionResult


def classify_by_rules(
	extraction: ExtractionResult | None,
	mime_type: str,
	file_name: str,
	file_size: int = 0,
) -> dict:
	rules = frappe.get_all(
		"Drive Classification Rule",
		filters={"is_active": 1},
		fields=["*"],
		order_by="priority asc",
	)

	result: dict = {}
	for rule in rules:
		if _evaluate_rule(rule, extraction, mime_type, file_name, file_size):
			result["category"] = rule.assign_category
			result["sub_category"] = rule.assign_sub_category
			result["tags"] = [t.strip() for t in (rule.assign_tags or "").split(",") if t.strip()]
			break

	return result


def _evaluate_rule(rule, extraction: ExtractionResult | None, mime: str, file_name: str, file_size: int) -> bool:
	field = rule.condition_field
	op = rule.condition_operator
	value = (rule.condition_value or "").lower()
	text = (extraction.text if extraction else "") or ""

	subject_map = {
		"mime_type": (mime or "").lower(),
		"extension": file_name.rsplit(".", 1)[-1].lower() if "." in file_name else "",
		"keyword": text.lower(),
		"size": str(file_size),
	}
	subject = subject_map.get(field, "")

	ops = {
		"equals": lambda s, v: s == v,
		"contains": lambda s, v: v in s,
		"starts_with": lambda s, v: s.startswith(v),
		"ends_with": lambda s, v: s.endswith(v),
		"regex": lambda s, v: bool(re.search(v, s, re.IGNORECASE)),
		"gt": lambda s, v: float(s or 0) > float(v or 0),
		"lt": lambda s, v: float(s or 0) < float(v or 0),
	}
	fn = ops.get(op)
	return fn(subject, value) if fn else False
