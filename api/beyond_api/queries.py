"""Shared opportunity filters, listing, and hybrid search."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from sqlalchemy import Select, and_, func, or_, select
from sqlalchemy.orm import Session, joinedload

from beyond_api.embeddings import backfill_missing_embeddings, embed_query, embeddings_configured
from beyond_api.lifecycle import still_open_clause
from beyond_api.lookups import lookup_by_code
from beyond_api.models import Category, FundingType, LocationMode, Opportunity, Status
from beyond_api.time import india_today


@dataclass
class OpportunityFilters:
    category: str | None = None
    status: str | None = None
    location_mode: str | None = None
    funding_type: str | None = None
    women_only: bool | None = None
    age: int | None = None
    student_class: int | None = None
    who: str | None = None
    deadline_window: str | None = None
    funding_group: str | None = None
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
    if filters.funding_group:
        codes = FUNDING_GROUPS[filters.funding_group]
        funding_ids = [lookup_by_code(session, FundingType, code).id for code in codes]
        stmt = stmt.where(Opportunity.funding_type_id.in_(funding_ids))
    if filters.who:
        stmt = stmt.where(who_clause(filters.who))
    if filters.deadline_window:
        stmt = stmt.where(deadline_window_clause(filters.deadline_window))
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


FUNDING_GROUPS = {
    "fully_funded": ("fully_funded",),
    "partly_funded": ("partial", "stipend"),
    "free": ("free",),
    "paid": ("paid",),
}
WHO_VALUES = ("class_8_10", "class_11_12", "college", "girls")
DEADLINE_WINDOWS = ("this_month", "next_3_months", "rolling", "check_site", "closing_soon")
SCHOOL_LEVEL_MARKERS = ("school", "high_school", "high school", "secondary", "k-12", "k12")
COLLEGE_LEVEL_MARKERS = ("undergraduate", "postgraduate", "undergrad", "postgrad", "college", "university")


def public_filters(**kwargs: Any) -> OpportunityFilters:
    return OpportunityFilters(published_only=True, active_only=True, include_expired=False, **kwargs)


def _level_text_matches(markers: tuple[str, ...]):
    return or_(*[Opportunity.education_levels.ilike(f"%{marker}%") for marker in markers])


def _class_overlaps(low: int, high: int):
    return and_(
        or_(Opportunity.min_class.is_(None), Opportunity.min_class <= high),
        or_(Opportunity.max_class.is_(None), Opportunity.max_class >= low),
    )


def who_clause(who: str):
    """Map browse chips onto class range, education-level text, and women_only.

    Class 8-10 and Class 11-12 use an explicit class range when either bound is set.
    If both class bounds are null, a school-like education level matches both school
    chips, because the row does not say which classes it covers. Null education
    levels do not match a school or college chip. Girls only is women_only true.
    """
    if who == "girls":
        return Opportunity.women_only.is_(True)
    if who == "college":
        return and_(Opportunity.education_levels.is_not(None), _level_text_matches(COLLEGE_LEVEL_MARKERS))
    low, high = (8, 10) if who == "class_8_10" else (11, 12)
    has_class = or_(Opportunity.min_class.is_not(None), Opportunity.max_class.is_not(None))
    school_without_class = and_(
        Opportunity.min_class.is_(None),
        Opportunity.max_class.is_(None),
        Opportunity.education_levels.is_not(None),
        _level_text_matches(SCHOOL_LEVEL_MARKERS),
    )
    return or_(and_(has_class, _class_overlaps(low, high)), school_without_class)


def add_months(day: date, months: int) -> date:
    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(day.day, last))


def deadline_window_clause(window: str, today: date | None = None):
    """Deadline chips use Asia/Kolkata dates.

    Rolling rows stay in the rolling chip even if a deadline is also stored.
    Check official site means no deadline and not rolling.
    """
    day = today or india_today()
    dated = and_(Opportunity.is_rolling.is_(False), Opportunity.application_deadline.is_not(None))
    if window == "rolling":
        return Opportunity.is_rolling.is_(True)
    if window == "check_site":
        return and_(Opportunity.is_rolling.is_(False), Opportunity.application_deadline.is_(None))
    if window == "this_month":
        month_end = date(day.year, day.month, calendar.monthrange(day.year, day.month)[1])
        return and_(dated, Opportunity.application_deadline >= day, Opportunity.application_deadline <= month_end)
    if window == "closing_soon":
        return and_(dated, Opportunity.application_deadline >= day, Opportunity.application_deadline <= day + timedelta(days=45))
    horizon = add_months(day, 3)
    return and_(dated, Opportunity.application_deadline >= day, Opportunity.application_deadline <= horizon)


def browse_counts(session: Session) -> dict[str, list[dict[str, str | int]]]:
    """Count public open rows for each browse chip. Zero-count chips are omitted."""
    filters = public_filters()

    def count_where(extra) -> int:
        stmt = apply_filters(select(func.count()).select_from(Opportunity), session, filters).where(extra)
        return int(session.scalar(stmt) or 0)

    categories = session.scalars(select(Category).where(Category.is_active.is_(True)).order_by(Category.sort_order)).all()
    modes = session.scalars(select(LocationMode).where(LocationMode.is_active.is_(True)).order_by(LocationMode.sort_order)).all()
    kind = [
        {"code": row.code, "label": row.label, "count": count_where(Opportunity.category_id == row.id)}
        for row in categories
    ]
    mode = [
        {"code": row.code, "label": row.label, "count": count_where(Opportunity.location_mode_id == row.id)}
        for row in modes
    ]
    funding_labels = {
        "fully_funded": "Fully funded",
        "partly_funded": "Partly funded",
        "free": "Free to join",
        "paid": "Paid",
    }
    funding = []
    for code, label in funding_labels.items():
        ids = [lookup_by_code(session, FundingType, item).id for item in FUNDING_GROUPS[code]]
        funding.append({"code": code, "label": label, "count": count_where(Opportunity.funding_type_id.in_(ids))})
    who_labels = {
        "class_8_10": "Class 8–10",
        "class_11_12": "Class 11–12",
        "college": "College/University",
        "girls": "Girls only",
    }
    who = [{"code": code, "label": label, "count": count_where(who_clause(code))} for code, label in who_labels.items()]
    deadline_labels = {
        "this_month": "Closing this month",
        "next_3_months": "Closing in the next 3 months",
        "rolling": "Open all year or rolling",
        "check_site": "Check official site",
    }
    deadline = [
        {"code": code, "label": label, "count": count_where(deadline_window_clause(code))}
        for code, label in deadline_labels.items()
    ]
    return {
        "kind": [item for item in kind if item["count"]],
        "mode": [item for item in mode if item["count"]],
        "funding": [item for item in funding if item["count"]],
        "who": [item for item in who if item["count"]],
        "deadline": [item for item in deadline if item["count"]],
    }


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
