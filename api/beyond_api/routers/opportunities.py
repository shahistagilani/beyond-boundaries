"""Public opportunity read and search endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from beyond_api.db import get_db
from beyond_api.lifecycle import compute_is_open
from beyond_api.models import Opportunity
from beyond_api.queries import list_opportunities, opportunity_load_options, public_filters, search_opportunities
from beyond_api.schemas import OpportunityPublic, OpportunityPublicListResponse, OpportunityPublicSearchResponse
from beyond_api.serialize import serialize_opportunity

router = APIRouter(tags=["opportunities"])


def _filters(
    category: str | None,
    location_mode: str | None,
    funding_type: str | None,
    women_only: bool | None,
    age: int | None,
    student_class: int | None,
):
    return public_filters(
        category=category,
        location_mode=location_mode,
        funding_type=funding_type,
        women_only=women_only,
        age=age,
        student_class=student_class,
    )


@router.get(
    "/opportunities",
    response_model=OpportunityPublicListResponse,
    summary="List active published opportunities",
    description=(
        "Return active opportunities with paging. Active means status is published, deleted_at is "
        "null, and the listing is still open: is_rolling is true, application_deadline is null "
        "(check the official site), or application_deadline is on or after today in Asia/Kolkata. "
        "Expired listings never appear here. Sort by deadline (default) or title."
    ),
)
def list_public_opportunities(
    session: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="1-based page number."),
    page_size: int = Query(20, ge=1, le=100, description="Items per page, maximum 100."),
    sort: str = Query("deadline", description="Sort by deadline (soonest first) or title."),
    category: str | None = Query(None, description="Category lookup code, such as scholarship."),
    location_mode: str | None = Query(None, description="Location mode code: online, in_person, or hybrid."),
    funding_type: str | None = Query(None, description="Funding type code, such as fully_funded."),
    women_only: bool | None = Query(None, description="When true, only women-only opportunities."),
    age: int | None = Query(None, ge=1, le=120, description="Applicant age. Rows with empty age bounds still match."),
    student_class: int | None = Query(
        None, ge=1, le=12, alias="class", description="Indian school class. Rows with empty class bounds still match."
    ),
) -> OpportunityPublicListResponse:
    if sort not in {"deadline", "title"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="sort must be deadline or title.")
    rows, total = list_opportunities(
        session,
        _filters(category, location_mode, funding_type, women_only, age, student_class),
        page=page,
        page_size=page_size,
        sort=sort,
    )
    return OpportunityPublicListResponse(
        items=[serialize_opportunity(row, public=True) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/opportunities/search",
    response_model=OpportunityPublicSearchResponse,
    summary="Search active opportunities in natural language",
    description=(
        "Hybrid search for students and later agents. Hard filters run first: published, not deleted, "
        "and still open in Asia/Kolkata (rolling, unknown deadline, or deadline today or later), plus "
        "optional age, class, category, location mode, funding type, and women_only. Expired listings "
        "are excluded. Remaining rows are ranked by vector similarity against the stored embedding. "
        "If embeddings or AI Gateway credentials are unavailable, ranking falls back to Postgres "
        "full-text search, then to a simple text match."
    ),
)
def search_public_opportunities(
    session: Session = Depends(get_db),
    q: str = Query(..., min_length=1, description="Natural-language query, such as fully funded masters in Europe."),
    page: int = Query(1, ge=1, description="1-based page number."),
    page_size: int = Query(20, ge=1, le=100, description="Items per page, maximum 100."),
    category: str | None = Query(None, description="Category lookup code."),
    location_mode: str | None = Query(None, description="Location mode code."),
    funding_type: str | None = Query(None, description="Funding type code."),
    women_only: bool | None = Query(None, description="When true, only women-only opportunities."),
    age: int | None = Query(None, ge=1, le=120, description="Applicant age."),
    student_class: int | None = Query(None, ge=1, le=12, alias="class", description="Indian school class."),
) -> OpportunityPublicSearchResponse:
    rows, total, ranking = search_opportunities(
        session,
        _filters(category, location_mode, funding_type, women_only, age, student_class),
        q.strip(),
        page=page,
        page_size=page_size,
    )
    return OpportunityPublicSearchResponse(
        items=[serialize_opportunity(row, public=True) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
        query=q.strip(),
        ranking=ranking,
    )


@router.get(
    "/opportunities/{slug}",
    response_model=OpportunityPublic,
    summary="Get one active opportunity by slug",
    description=(
        "Return a single active opportunity by its URL slug. Public callers get 404 when the row is "
        "missing, unpublished, soft-deleted, or expired in Asia/Kolkata. A null application_deadline "
        "means the date was not confirmed; read timeline_notes and the official URL. is_open is true "
        "for every public detail response."
    ),
)
def get_public_opportunity(slug: str, session: Session = Depends(get_db)) -> OpportunityPublic:
    row = session.scalar(
        select(Opportunity)
        .options(*opportunity_load_options())
        .where(Opportunity.slug == slug, Opportunity.deleted_at.is_(None))
    )
    if row is None or not compute_is_open(row):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found.")
    return serialize_opportunity(row, public=True)
