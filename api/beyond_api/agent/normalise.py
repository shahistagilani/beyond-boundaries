"""Coerce model extraction output into OpportunityWrite-compatible data."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import ValidationError

from beyond_api.schemas import OpportunityWrite

BOOL_FIELDS = {"women_only", "is_rolling", "is_verified"}
INT_FIELDS = {"min_age", "max_age", "min_class", "max_class"}
DATE_FIELDS = {"application_opens", "application_deadline", "program_start", "program_end"}
TRUE_VALUES = {"true", "yes", "y", "1"}
FALSE_VALUES = {"false", "no", "n", "0", ""}


def _as_bool(value: Any) -> bool | None:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in {0, 1}:
        return bool(value)
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in TRUE_VALUES:
            return True
        if lowered in FALSE_VALUES:
            return False
    return None


def _as_tags(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        parts = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(parts) or None
    text = str(value).strip()
    return text or None


def _as_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    raise ValueError("not an integer")


def normalise_extracted(extracted: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Return write data and the names of fields that were coerced or dropped."""
    allowed = set(OpportunityWrite.model_fields)
    cleaned: dict[str, Any] = {}
    notes: list[str] = []

    for key, value in extracted.items():
        if key not in allowed:
            continue
        try:
            if key in BOOL_FIELDS:
                coerced = _as_bool(value)
                if coerced is None:
                    notes.append(key)
                    cleaned[key] = False
                else:
                    if value is None or not isinstance(value, bool):
                        notes.append(key)
                    cleaned[key] = coerced
                continue
            if key == "tags":
                cleaned[key] = _as_tags(value)
                if isinstance(value, list):
                    notes.append("tags")
                continue
            if key in INT_FIELDS:
                cleaned[key] = _as_int(value)
                continue
            if key in DATE_FIELDS:
                if value in {None, ""}:
                    cleaned[key] = None
                elif isinstance(value, (date, datetime)):
                    cleaned[key] = value
                else:
                    cleaned[key] = date.fromisoformat(str(value)[:10])
                continue
            if isinstance(value, str):
                cleaned[key] = value.strip() or None if key not in {"slug", "title", "category_code", "status_code", "official_url"} else value.strip()
                continue
            cleaned[key] = value
        except Exception:
            notes.append(key)

    cleaned["status_code"] = "draft"
    # Drop any remaining field that OpportunityWrite rejects, one at a time.
    while True:
        try:
            OpportunityWrite.model_validate(cleaned)
            break
        except ValidationError as exc:
            bad = []
            for error in exc.errors():
                loc = error.get("loc") or ()
                if loc and isinstance(loc[0], str) and loc[0] in cleaned and loc[0] not in {"slug", "title", "category_code", "official_url"}:
                    bad.append(loc[0])
            if not bad:
                raise
            for key in bad:
                cleaned.pop(key, None)
                if key not in notes:
                    notes.append(key)
    return cleaned, notes
