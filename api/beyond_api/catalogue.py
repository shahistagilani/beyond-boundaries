"""Shared catalogue operations used by HTTP admin routes and MCP tools."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from urllib.parse import urlparse
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from beyond_api.embeddings import embed_query, embeddings_configured, maybe_set_embedding
from beyond_api.lookups import lookup_by_code
from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Opportunity, Status
from beyond_api.queries import opportunity_load_options, public_filters, search_opportunities
from beyond_api.schemas import OpportunityPatch, OpportunityWrite
from beyond_api.serialize import serialize_opportunity

_STOPWORDS = {"the", "and", "for", "with", "from", "india", "program", "programme", "a", "an", "of", "to", "in"}


def load_opportunity(session: Session, opportunity_id: UUID) -> Opportunity:
    row = session.scalar(
        select(Opportunity).options(*opportunity_load_options()).where(Opportunity.id == opportunity_id)
    )
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found.")
    return row


def apply_write(session: Session, row: Opportunity, payload: OpportunityWrite | OpportunityPatch, *, creating: bool) -> None:
    data = payload.model_dump(exclude_unset=not creating)
    mapping = {
        "category_code": (Category, "category_id"),
        "status_code": (Status, "status_id"),
        "eligibility_basis_code": (EligibilityBasis, "eligibility_basis_id"),
        "location_mode_code": (LocationMode, "location_mode_id"),
        "funding_type_code": (FundingType, "funding_type_id"),
    }
    for code_field, (model, id_field) in mapping.items():
        if code_field in data:
            code = data.pop(code_field)
            if code is None:
                setattr(row, id_field, None)
            else:
                setattr(row, id_field, lookup_by_code(session, model, code).id)
    data.pop("created_by", None)
    data.pop("updated_by", None)
    for key, value in data.items():
        if hasattr(row, key):
            setattr(row, key, value)


def create_opportunity_row(session: Session, payload: OpportunityWrite, actor: str) -> Opportunity:
    existing = session.scalar(select(Opportunity).where(Opportunity.slug == payload.slug))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That slug is already used.")
    row = Opportunity(
        slug=payload.slug,
        title=payload.title,
        official_url=payload.official_url,
        created_by=actor,
        category_id=lookup_by_code(session, Category, payload.category_code).id,
        status_id=lookup_by_code(session, Status, payload.status_code).id,
    )
    session.add(row)
    session.flush()
    apply_write(session, row, payload, creating=True)
    session.flush()
    session.refresh(row)
    maybe_set_embedding(row)
    session.commit()
    return load_opportunity(session, row.id)


def update_opportunity_row(session: Session, opportunity_id: UUID, payload: OpportunityPatch, actor: str) -> Opportunity:
    row = load_opportunity(session, opportunity_id)
    if payload.slug and payload.slug != row.slug:
        clash = session.scalar(select(Opportunity).where(Opportunity.slug == payload.slug))
        if clash is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That slug is already used.")
    apply_write(session, row, payload, creating=False)
    row.updated_by = actor
    row.updated_at = datetime.now(timezone.utc)
    session.flush()
    session.refresh(row)
    maybe_set_embedding(row)
    session.commit()
    return load_opportunity(session, row.id)


def set_status(session: Session, opportunity_id: UUID, status_code: str, actor: str) -> Opportunity:
    return update_opportunity_row(
        session,
        opportunity_id,
        OpportunityPatch(status_code=status_code),
        actor,
    )


def normalize_url(url: str | None) -> str | None:
    if not url or not url.strip():
        return None
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower().removeprefix("www.")
    path = (parsed.path or "").rstrip("/").lower()
    if not host:
        return url.strip().rstrip("/").lower()
    return f"{host}{path}"


def _tokens(value: str) -> list[str]:
    return [token for token in re.findall(r"[a-z0-9]+", value.lower()) if token not in _STOPWORDS and len(token) > 1]


def _title_matches(query: str, title: str, slug: str) -> bool:
    needle = query.strip().lower()
    haystack = f"{title} {slug.replace('-', ' ')}".lower()
    if len(needle) >= 4 and needle in haystack:
        return True
    query_tokens = _tokens(query)
    title_tokens = set(_tokens(haystack))
    if len(query_tokens) >= 2 and all(token in title_tokens for token in query_tokens):
        return True
    return False


def find_duplicate_matches(
    session: Session,
    *,
    title: str | None = None,
    offered_by: str | None = None,
    official_url: str | None = None,
    application_url: str | None = None,
) -> list[dict]:
    """Return likely duplicates using partial titles, URLs, organiser, and embeddings."""
    rows = list(
        session.scalars(
            select(Opportunity).options(*opportunity_load_options()).where(Opportunity.deleted_at.is_(None))
        ).unique()
    )
    wanted_urls = {normalize_url(official_url), normalize_url(application_url)} - {None}
    scored: dict[UUID, dict] = {}

    def add(row: Opportunity, reason: str, score: float) -> None:
        current = scored.get(row.id)
        if current is None:
            scored[row.id] = {"row": row, "reasons": [reason], "score": score}
            return
        if reason not in current["reasons"]:
            current["reasons"].append(reason)
        current["score"] = max(current["score"], score)

    for row in rows:
        row_urls = {normalize_url(row.official_url), normalize_url(row.application_url)} - {None}
        if wanted_urls and row_urls & wanted_urls:
            add(row, "url", 1.0)
        if title and _title_matches(title, row.title, row.slug):
            add(row, "title", 0.86)
        if offered_by and row.offered_by and offered_by.strip().lower() in row.offered_by.lower():
            if title and _title_matches(title, row.title, row.slug):
                add(row, "organiser", 0.9)
            elif not title:
                add(row, "organiser", 0.7)

    query_text = " ".join(part for part in [title, offered_by] if part and part.strip())
    if query_text and embeddings_configured():
        vector = embed_query(query_text)
        if vector is not None:
            distance = Opportunity.embedding.cosine_distance(vector)
            nearest = session.execute(
                select(Opportunity, distance.label("distance"))
                .options(*opportunity_load_options())
                .where(Opportunity.deleted_at.is_(None), Opportunity.embedding.is_not(None))
                .order_by(distance)
                .limit(5)
            ).unique()
            for row, dist in nearest:
                if dist is None:
                    continue
                similarity = 1 - float(dist)
                if similarity >= 0.78:
                    add(row, "semantic", similarity)

    matches = sorted(scored.values(), key=lambda item: item["score"], reverse=True)[:10]
    return [
        {
            **serialize_opportunity(item["row"]).model_dump(mode="json"),
            "match_reasons": item["reasons"],
            "match_score": round(item["score"], 3),
        }
        for item in matches
    ]


def find_duplicate_rows(
    session: Session,
    *,
    title: str | None,
    offered_by: str | None,
    official_url: str | None,
    application_url: str | None = None,
) -> list[Opportunity]:
    matches = find_duplicate_matches(
        session,
        title=title,
        offered_by=offered_by,
        official_url=official_url,
        application_url=application_url,
    )
    ids = [UUID(item["id"]) for item in matches]
    if not ids:
        return []
    rows = list(
        session.scalars(
            select(Opportunity).options(*opportunity_load_options()).where(Opportunity.id.in_(ids))
        ).unique()
    )
    by_id = {row.id: row for row in rows}
    return [by_id[item_id] for item_id in ids if item_id in by_id]


def public_search(session: Session, query: str, **filters):
    return search_opportunities(session, public_filters(**filters), query, page=1, page_size=20)


def serialize_rows(rows: list[Opportunity]) -> list[dict]:
    return [serialize_opportunity(row, public=True).model_dump(mode="json") for row in rows]
