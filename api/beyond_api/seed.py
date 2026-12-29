"""Idempotent lookup and catalogue seeding."""

from __future__ import annotations

import re
import uuid
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from beyond_api.models import (
    Category,
    EligibilityBasis,
    FundingType,
    LocationMode,
    Opportunity,
    Status,
)
from beyond_api.source import load_catalogue

SEED_NS = uuid.UUID("8b17cb22-b7d8-5df4-b609-ce38ba207728")
SEED_ACTOR = "seed"

CATEGORIES = [
    ("scholarship", "Scholarship", "Awards that help pay for study.", "scholarship", 10),
    ("grant", "Grant", "Need-based or repayable study support listed separately from scholarships.", "grant", 20),
    ("exchange", "Student exchange", "School or university exchanges abroad.", "exchange", 30),
    ("fellowship", "Fellowship", "Structured fellowships for study, teaching, or research.", "fellowship", 40),
    ("conference", "Conference", "Student conferences and summits.", "conference", 50),
    ("mun", "Model UN", "Model United Nations conferences.", "mun", 60),
    ("internship", "Internship", "Internships and placements.", "internship", 70),
    ("externship", "Externship", "Observerships and externships, often in medicine.", "externship", 80),
]
STATUSES = [
    ("draft", "Draft", 10),
    ("published", "Published", 20),
    ("closed", "Closed", 30),
    ("archived", "Archived", 40),
]
LOCATION_MODES = [
    ("online", "Online", 10),
    ("in_person", "In person", 20),
    ("hybrid", "Hybrid", 30),
]
FUNDING_TYPES = [
    ("fully_funded", "Fully funded", 10),
    ("partial", "Partial funding", 20),
    ("stipend", "Stipend", 30),
    ("free", "Free", 40),
    ("paid", "Paid / self-funded", 50),
]
ELIGIBILITY_BASES = [
    ("merit", "Merit", 10),
    ("need", "Need", 20),
    ("merit_and_need", "Merit and need", 30),
    ("open", "Open", 40),
]

LEVEL_LABELS = {
    "school": "School",
    "undergrad": "Undergraduate",
    "postgrad": "Postgraduate",
}
COST_TO_FUNDING = {
    "fully-funded": "fully_funded",
    "partial": "partial",
    "paid": "paid",
}

CLASS_HINTS = {
    "nmmss": (9, 12),
    "yasasvi-schools": (9, 12),
    "yes-india": (8, 11),
    "hmun-india": (8, 12),
}
AGE_HINTS = {
    "rotary-youth-exchange": (15, 19),
    "charpak-masters": (None, 30),
    "charpak-exchange": (None, 30),
    "charpak-summer": (None, 30),
    "pm-internship": (18, 25),
    "one-young-world": (18, 30),
    "hpair": (18, None),
    "narotam-sekhsaria": (None, 29),
    "aga-khan-isp": (None, 30),
}


def stable_id(kind: str, code: str) -> uuid.UUID:
    return uuid.uuid5(SEED_NS, f"{kind}:{code}")


def _upsert_lookup(session: Session, model: type[Any], code: str, values: dict[str, Any]) -> Any:
    row = session.scalar(select(model).where(model.code == code))
    if row is None:
        row = model(id=stable_id(model.__tablename__, code), code=code, **values)
        session.add(row)
    else:
        for key, value in values.items():
            setattr(row, key, value)
    return row


def seed_lookups(session: Session) -> None:
    for code, label, description, icon, sort_order in CATEGORIES:
        _upsert_lookup(
            session,
            Category,
            code,
            {
                "label": label,
                "description": description,
                "icon": icon,
                "sort_order": sort_order,
                "is_active": True,
            },
        )
    for code, label, sort_order in STATUSES:
        _upsert_lookup(session, Status, code, {"label": label, "sort_order": sort_order, "is_active": True})
    for code, label, sort_order in LOCATION_MODES:
        _upsert_lookup(
            session, LocationMode, code, {"label": label, "sort_order": sort_order, "is_active": True}
        )
    for code, label, sort_order in FUNDING_TYPES:
        _upsert_lookup(
            session, FundingType, code, {"label": label, "sort_order": sort_order, "is_active": True}
        )
    for code, label, sort_order in ELIGIBILITY_BASES:
        _upsert_lookup(
            session,
            EligibilityBasis,
            code,
            {"label": label, "sort_order": sort_order, "is_active": True},
        )
    session.flush()


def _codes(session: Session, model: type[Any]) -> dict[str, Any]:
    return {row.code: row for row in session.scalars(select(model))}


def _education_levels(levels: list[str]) -> str:
    return ", ".join(LEVEL_LABELS.get(level, level) for level in levels)


def _location_mode(locations: list[str]) -> str:
    unique = set(locations)
    if unique == {"online"}:
        return "online"
    if "online" in unique and unique - {"online"}:
        return "hybrid"
    return "in_person"


def _country(locations: list[str]) -> str | None:
    unique = set(locations)
    if unique <= {"india", "online"} and "india" in unique:
        return "India"
    if unique == {"online"}:
        return None
    return None


def _eligibility_basis(text: str) -> str:
    lowered = text.lower()
    need = any(token in lowered for token in ("income", "need", "means"))
    merit = any(token in lowered for token in ("merit", "percentile", "rank", "marks", "%", "top "))
    if need and merit:
        return "merit_and_need"
    if need:
        return "need"
    if merit:
        return "merit"
    return "open"


def _verified_at(value: str) -> datetime:
    parsed = date.fromisoformat(value)
    return datetime(parsed.year, parsed.month, parsed.day, tzinfo=timezone.utc)


def map_source_opportunity(item: dict[str, Any], lookups: dict[str, dict[str, Any]]) -> dict[str, Any]:
    slug = item["id"]
    locations = list(item.get("locations") or [])
    min_class, max_class = CLASS_HINTS.get(slug, (None, None))
    min_age, max_age = AGE_HINTS.get(slug, (None, None))
    deadline = item.get("deadline")
    tags = ", ".join(
        [
            item.get("category") or "",
            *locations,
            *(item.get("levels") or []),
            item.get("cost") or "",
        ]
    )
    return {
        "id": stable_id("opportunities", slug),
        "slug": slug,
        "title": item["title"],
        "category_id": lookups["categories"][item["category"]].id,
        "status_id": lookups["statuses"]["published"].id,
        "official_url": item["officialUrl"],
        "created_by": SEED_ACTOR,
        "women_only": False,
        "is_rolling": False,
        "is_verified": True,
        "summary": item.get("summary"),
        "description": item.get("summary"),
        "offered_by": item.get("organiser"),
        "min_age": min_age,
        "max_age": max_age,
        "min_class": min_class,
        "max_class": max_class,
        "education_levels": _education_levels(list(item.get("levels") or [])),
        "eligibility_basis_id": lookups["eligibility_bases"][_eligibility_basis(item.get("eligibility") or "")].id,
        "eligibility_notes": item.get("eligibility"),
        "location_mode_id": lookups["location_modes"][_location_mode(locations)].id,
        "country": _country(locations),
        "funding_type_id": lookups["funding_types"][COST_TO_FUNDING[item["cost"]]].id,
        "funding_amount": item.get("funding"),
        "funding_notes": item.get("funding"),
        "application_deadline": date.fromisoformat(deadline) if deadline else None,
        "timeline_notes": item.get("deadlineNote"),
        "application_url": item["officialUrl"],
        "tags": re.sub(r"(, )+", ", ", tags).strip(", "),
        "updated_by": SEED_ACTOR,
        "last_verified_at": _verified_at(item.get("lastVerified") or date.today().isoformat()),
    }


def seed_opportunities(session: Session) -> int:
    catalogue = load_catalogue()
    lookups = {
        "categories": _codes(session, Category),
        "statuses": _codes(session, Status),
        "location_modes": _codes(session, LocationMode),
        "funding_types": _codes(session, FundingType),
        "eligibility_bases": _codes(session, EligibilityBasis),
    }
    written = 0
    for item in catalogue["opportunities"]:
        mapped = map_source_opportunity(item, lookups)
        existing = session.scalar(select(Opportunity).where(Opportunity.slug == mapped["slug"]))
        if existing is None:
            session.add(Opportunity(**mapped))
            written += 1
            continue
        if existing.created_by == SEED_ACTOR and (existing.updated_by in (None, SEED_ACTOR)):
            for key, value in mapped.items():
                if key in {"id", "created_by"}:
                    continue
                setattr(existing, key, value)
            existing.deleted_at = None
            written += 1
    session.flush()
    return written


def seed_all(session: Session) -> dict[str, int]:
    seed_lookups(session)
    count = seed_opportunities(session)
    session.commit()
    return {"opportunities": count}
