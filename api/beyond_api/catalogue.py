"""Shared catalogue operations used by HTTP admin routes and MCP tools."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from beyond_api.embeddings import maybe_set_embedding
from beyond_api.lookups import lookup_by_code
from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Opportunity, Status
from beyond_api.queries import opportunity_load_options, public_filters, search_opportunities
from beyond_api.schemas import OpportunityPatch, OpportunityWrite
from beyond_api.serialize import serialize_opportunity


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


def find_duplicate_rows(
    session: Session,
    *,
    title: str | None,
    offered_by: str | None,
    official_url: str | None,
) -> list[Opportunity]:
    clauses = []
    if official_url:
        clauses.append(Opportunity.official_url == official_url)
    if title:
        clauses.append(Opportunity.title.ilike(title.strip()))
    if offered_by and title:
        clauses.append(
            Opportunity.offered_by.ilike(offered_by.strip()) & Opportunity.title.ilike(f"%{title.strip()}%")
        )
    if not clauses:
        return []
    stmt = (
        select(Opportunity)
        .options(*opportunity_load_options())
        .where(Opportunity.deleted_at.is_(None), or_(*clauses))
        .order_by(Opportunity.title)
        .limit(20)
    )
    return list(session.scalars(stmt).unique())


def public_search(session: Session, query: str, **filters):
    return search_opportunities(session, public_filters(**filters), query, page=1, page_size=20)


def serialize_rows(rows: list[Opportunity]) -> list[dict]:
    return [serialize_opportunity(row).model_dump(mode="json") for row in rows]
