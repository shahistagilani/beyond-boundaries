"""Shared opportunity filters, listing, and hybrid search."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import Select, and_, func, or_, select
from sqlalchemy.orm import Session, joinedload

from beyond_api.embeddings import backfill_missing_embeddings, embed_query, embeddings_configured
from beyond_api.lifecycle import still_open_clause
from beyond_api.lookups import lookup_by_code
from beyond_api.models import Category, FundingType, LocationMode, Opportunity, Status


@dataclass
class OpportunityFilters:
    category: str | None = None
    status: str | None = None
    location_mode: str | None = None
    funding_type: str | None = None
    women_only: bool | None = None
    age: int | None = None
    student_class: int | None = None
    published_only: bool = True
    active_only: bool = True
    include_expired: bool = False
    include_deleted: bool = False
    q: str | None = None


def opportunity_load_options() -> tuple[Any, ...]:
    return (
        joinedload(Opportunity.category),
        joinedload(Opportunity.status),
        joinedload(Opportunity.eligibility_basis),
        joinedload(Opportunity.location_mode),
        joinedload(Opportunity.funding_type),
    )


def apply_filters(stmt: Select[Any], session: Session, filters: OpportunityFilters) -> Select[Any]:
    if not filters.include_deleted:
        stmt = stmt.where(Opportunity.deleted_at.is_(None))

    if filters.published_only or filters.active_only:
        published = lookup_by_code(session, Status, "published")
        stmt = stmt.where(Opportunity.status_id == published.id)
    elif filters.status:
        status = lookup_by_code(session, Status, filters.status)
        stmt = stmt.where(Opportunity.status_id == status.id)

    if filters.category:
        category = lookup_by_code(session, Category, filters.category)
        stmt = stmt.where(Opportunity.category_id == category.id)
    if filters.location_mode:
        mode = lookup_by_code(session, LocationMode, filters.location_mode)
        stmt = stmt.where(Opportunity.location_mode_id == mode.id)
    if filters.funding_type:
        funding = lookup_by_code(session, FundingType, filters.funding_type)
        stmt = stmt.where(Opportunity.funding_type_id == funding.id)
    if filters.women_only is not None:
        stmt = stmt.where(Opportunity.women_only.is_(filters.women_only))
    if filters.age is not None:
        stmt = stmt.where(
            and_(
                or_(Opportunity.min_age.is_(None), Opportunity.min_age <= filters.age),
                or_(Opportunity.max_age.is_(None), Opportunity.max_age >= filters.age),
            )
        )
    if filters.student_class is not None:
        stmt = stmt.where(
            and_(
                or_(Opportunity.min_class.is_(None), Opportunity.min_class <= filters.student_class),
                or_(Opportunity.max_class.is_(None), Opportunity.max_class >= filters.student_class),
            )
        )

    # Public reads always hide expired rows. Admin lists hide them unless include_expired is true.
    if filters.active_only or not filters.include_expired:
        stmt = stmt.where(still_open_clause())
    return stmt


def public_filters(**kwargs: Any) -> OpportunityFilters:
    return OpportunityFilters(published_only=True, active_only=True, include_expired=False, **kwargs)


def list_opportunities(
    session: Session,
    filters: OpportunityFilters,
    *,
    page: int,
    page_size: int,
    sort: str,
) -> tuple[list[Opportunity], int]:
    stmt = apply_filters(select(Opportunity).options(*opportunity_load_options()), session, filters)
    count_stmt = apply_filters(select(func.count()).select_from(Opportunity), session, filters)
    total = int(session.scalar(count_stmt) or 0)

    if sort == "title":
        stmt = stmt.order_by(Opportunity.title.asc())
    elif sort == "created":
        stmt = stmt.order_by(Opportunity.created_at.desc(), Opportunity.title.asc())
    elif sort == "updated":
        stmt = stmt.order_by(Opportunity.updated_at.desc(), Opportunity.title.asc())
    else:
        stmt = stmt.order_by(
            Opportunity.application_deadline.asc().nulls_last(),
            Opportunity.title.asc(),
        )
    offset = (page - 1) * page_size
    rows = list(session.scalars(stmt.offset(offset).limit(page_size)).unique())
    return rows, total


def search_opportunities(
    session: Session,
    filters: OpportunityFilters,
    query: str,
    *,
    page: int,
    page_size: int,
) -> tuple[list[Opportunity], int, str]:
    ranking = "full_text"
    # Embed before the first query so the pooled connection is not held during
    # the AI Gateway round trip. Holding it exhausted the pool under concurrency.
    query_vector = embed_query(query) if embeddings_configured() else None
    base = apply_filters(select(Opportunity).options(*opportunity_load_options()), session, filters)
    count_base = apply_filters(select(func.count()).select_from(Opportunity), session, filters)
    if embeddings_configured():
        missing = session.scalar(
            apply_filters(
                select(func.count()).select_from(Opportunity).where(Opportunity.embedding.is_(None)),
                session,
                filters,
            )
        )
        if missing:
            backfill_missing_embeddings(session, limit=20)

    ts_query = func.websearch_to_tsquery("english", query)
    keyword_rank = func.ts_rank(Opportunity.search_vector, ts_query)
    text_match = _text_match(query, ts_query)

    if query_vector is not None:
        has_vectors = session.scalar(
            apply_filters(
                select(func.count()).select_from(Opportunity).where(Opportunity.embedding.is_not(None)),
                session,
                filters,
            )
        )
        if has_vectors:
            ranking = "hybrid"
            distance = Opportunity.embedding.cosine_distance(query_vector)
            vector_score = 1 - distance
            hybrid_score = (vector_score * 0.7) + (keyword_rank * 0.3)
            stmt = base.order_by(
                hybrid_score.desc().nulls_last(),
                Opportunity.title.asc(),
            )
            total = int(session.scalar(count_base) or 0)
            rows = list(session.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).unique())
            return rows, total, ranking

    stmt = base.where(text_match).order_by(
        keyword_rank.desc(),
        Opportunity.title.asc(),
    )
    count_stmt = count_base.where(text_match)
    total = int(session.scalar(count_stmt) or 0)
    rows = list(session.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).unique())
    return rows, total, ranking


def _text_match(query: str, ts_query):
    like = f"%{query}%"
    clauses = [
        Opportunity.search_vector.op("@@")(ts_query),
        Opportunity.title.ilike(like),
        Opportunity.summary.ilike(like),
        Opportunity.description.ilike(like),
        Opportunity.offered_by.ilike(like),
        Opportunity.tags.ilike(like),
        Opportunity.eligibility_notes.ilike(like),
        Opportunity.education_levels.ilike(like),
        Opportunity.country.ilike(like),
        Opportunity.category.has(Category.label.ilike(like)),
        Opportunity.category.has(Category.code.ilike(like)),
    ]
    tokens = [token for token in query.replace(",", " ").split() if len(token) > 2]
    for token in tokens[:8]:
        token_like = f"%{token}%"
        clauses.extend(
            [
                Opportunity.title.ilike(token_like),
                Opportunity.summary.ilike(token_like),
                Opportunity.description.ilike(token_like),
                Opportunity.tags.ilike(token_like),
                Opportunity.country.ilike(token_like),
            ]
        )
    if "america" in query.lower() or "usa" in query.lower() or "u.s." in query.lower():
        clauses.extend(
            [
                Opportunity.country.ilike("%United States%"),
                Opportunity.tags.ilike("%USA%"),
                Opportunity.description.ilike("%United States%"),
                Opportunity.summary.ilike("%United States%"),
            ]
        )
    return or_(*clauses)
