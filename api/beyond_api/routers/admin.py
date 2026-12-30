"""Admin write endpoints. Every route requires the admin bearer token."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from beyond_api.auth import require_admin
from beyond_api.blob import upload_opportunity_image
from beyond_api.db import get_db
from beyond_api.embeddings import backfill_missing_embeddings, embeddings_configured, maybe_set_embedding
from beyond_api.lookups import get_lookup_model, get_lookup_or_404, lookup_by_code, serialize_lookup
from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Opportunity, Status
from beyond_api.catalogue import assert_no_duplicate, find_duplicate_matches
from beyond_api.queries import OpportunityFilters, list_opportunities, opportunity_load_options
from beyond_api.schemas import (
    ImageUploadResponse,
    LookupPatch,
    LookupValue,
    LookupWrite,
    OpportunityListResponse,
    OpportunityOut,
    OpportunityPatch,
    OpportunityWrite,
    ReindexResponse,
)
from beyond_api.serialize import serialize_opportunity

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


def _load_opportunity(session: Session, opportunity_id: UUID) -> Opportunity:
    row = session.scalar(
        select(Opportunity).options(*opportunity_load_options()).where(Opportunity.id == opportunity_id)
    )
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Opportunity not found.")
    return row


def _apply_write(session: Session, row: Opportunity, payload: OpportunityWrite | OpportunityPatch, *, creating: bool) -> None:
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


@router.get(
    "/opportunities",
    response_model=OpportunityListResponse,
    summary="List opportunities for admins",
    description=(
        "Admin catalogue listing. Unlike public reads, this can return drafts, closed rows, expired "
        "deadlines, and optionally soft-deleted rows. Use status to filter by lookup code. Set "
        "include_expired=false to hide listings whose confirmed deadline is before today in Asia/Kolkata."
    ),
)
def admin_list_opportunities(
    session: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="1-based page number."),
    page_size: int = Query(50, ge=1, le=200, description="Items per page, maximum 200."),
    sort: str = Query("deadline", description="Sort by deadline, title, created, or updated."),
    status_code: str | None = Query(None, alias="status", description="Optional status lookup code."),
    include_expired: bool = Query(
        True,
        description="When false, hide rows whose confirmed deadline is before today in Asia/Kolkata, unless rolling.",
    ),
    include_deleted: bool = Query(False, description="When true, include soft-deleted rows."),
    category: str | None = Query(None, description="Optional category lookup code."),
) -> OpportunityListResponse:
    if sort not in {"deadline", "title", "created", "updated"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort must be deadline, title, created, or updated.",
        )
    rows, total = list_opportunities(
        session,
        OpportunityFilters(
            category=category,
            status=status_code,
            published_only=False,
            active_only=False,
            include_expired=include_expired,
            include_deleted=include_deleted,
        ),
        page=page,
        page_size=page_size,
        sort=sort,
    )
    return OpportunityListResponse(
        items=[serialize_opportunity(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/opportunities/{opportunity_id}",
    response_model=OpportunityOut,
    summary="Get any opportunity by id",
    description=(
        "Return one opportunity by UUID, including drafts, expired deadlines, unpublished statuses, "
        "and soft-deleted rows. is_open still reports whether a public visitor would see it today."
    ),
)
def admin_get_opportunity(opportunity_id: UUID, session: Session = Depends(get_db)) -> OpportunityOut:
    return serialize_opportunity(_load_opportunity(session, opportunity_id))


@router.post(
    "/opportunities",
    response_model=OpportunityOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create an opportunity",
    description=(
        "Create a catalogue row. Required fields are slug, title, category_code, official_url, and "
        "status_code (default draft). Embedding is attempted after save and never blocks the write."
    ),
)
def create_opportunity(
    payload: OpportunityWrite,
    session: Session = Depends(get_db),
    actor: str = Depends(require_admin),
) -> OpportunityOut:
    existing = session.scalar(select(Opportunity).where(Opportunity.slug == payload.slug))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That slug is already used.")
    assert_no_duplicate(
        session,
        title=payload.title,
        offered_by=payload.offered_by,
        official_url=payload.official_url,
        application_url=payload.application_url,
    )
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
    _apply_write(session, row, payload, creating=True)
    session.flush()
    session.refresh(row)
    maybe_set_embedding(row)
    session.commit()
    return serialize_opportunity(_load_opportunity(session, row.id))


@router.patch(
    "/opportunities/{opportunity_id}",
    response_model=OpportunityOut,
    summary="Update an opportunity",
    description="Patch any stored field. Embedding is recomputed after save when the gateway is available.",
)
def update_opportunity(
    opportunity_id: UUID,
    payload: OpportunityPatch,
    session: Session = Depends(get_db),
    actor: str = Depends(require_admin),
) -> OpportunityOut:
    row = _load_opportunity(session, opportunity_id)
    if payload.slug and payload.slug != row.slug:
        clash = session.scalar(select(Opportunity).where(Opportunity.slug == payload.slug))
        if clash is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That slug is already used.")
    assert_no_duplicate(
        session,
        title=payload.title if payload.title is not None else row.title,
        offered_by=payload.offered_by if payload.offered_by is not None else row.offered_by,
        official_url=payload.official_url if payload.official_url is not None else row.official_url,
        application_url=payload.application_url if "application_url" in payload.model_fields_set else row.application_url,
        exclude_id=row.id,
        previous_official_url=row.official_url,
    )
    _apply_write(session, row, payload, creating=False)
    row.updated_by = actor
    row.updated_at = datetime.now(timezone.utc)
    session.flush()
    session.refresh(row)
    maybe_set_embedding(row)
    session.commit()
    return serialize_opportunity(_load_opportunity(session, row.id))


@router.get(
    "/opportunities/{opportunity_id}/duplicates",
    summary="Find duplicates of one opportunity",
    description="Compare one admin opportunity with the rest of the catalogue using title, URLs, organiser, and embeddings.",
)
def opportunity_duplicates(opportunity_id: UUID, session: Session = Depends(get_db)) -> dict:
    row = _load_opportunity(session, opportunity_id)
    matches = find_duplicate_matches(
        session,
        title=row.title,
        offered_by=row.offered_by,
        official_url=row.official_url,
        application_url=row.application_url,
    )
    return {"items": [item for item in matches if item["id"] != str(row.id)]}


@router.post(
    "/opportunities/{opportunity_id}/approve",
    response_model=OpportunityOut,
    summary="Approve and publish an opportunity",
    description="Set status to published, mark the listing verified, and stamp last_verified_at with the current time.",
)
def approve_opportunity(
    opportunity_id: UUID,
    session: Session = Depends(get_db),
    actor: str = Depends(require_admin),
) -> OpportunityOut:
    row = _load_opportunity(session, opportunity_id)
    published = lookup_by_code(session, Status, "published")
    now = datetime.now(timezone.utc)
    row.status_id = published.id
    row.is_verified = True
    row.last_verified_at = now
    row.updated_by = actor
    row.updated_at = now
    session.commit()
    return serialize_opportunity(_load_opportunity(session, row.id))


@router.delete(
    "/opportunities/{opportunity_id}",
    response_model=OpportunityOut,
    summary="Soft-delete an opportunity",
    description="Set deleted_at instead of removing the row. Public list, search, and detail endpoints hide it.",
)
def delete_opportunity(
    opportunity_id: UUID,
    session: Session = Depends(get_db),
    actor: str = Depends(require_admin),
) -> OpportunityOut:
    row = _load_opportunity(session, opportunity_id)
    row.deleted_at = datetime.now(timezone.utc)
    row.updated_by = actor
    row.updated_at = datetime.now(timezone.utc)
    session.commit()
    return serialize_opportunity(_load_opportunity(session, row.id))


@router.post(
    "/opportunities/{opportunity_id}/image",
    response_model=ImageUploadResponse,
    summary="Upload an opportunity image",
    description=(
        "Upload a JPEG, PNG, WebP, or GIF to Vercel Blob and store the public URL on image_url. "
        "Requires BLOB_READ_WRITE_TOKEN. Optional image_alt is stored with the file."
    ),
)
async def upload_image(
    opportunity_id: UUID,
    file: UploadFile = File(..., description="Image file to store on Vercel Blob."),
    image_alt: str | None = Form(None, description="Alt text for the uploaded banner."),
    session: Session = Depends(get_db),
    actor: str = Depends(require_admin),
) -> ImageUploadResponse:
    row = _load_opportunity(session, opportunity_id)
    url = await upload_opportunity_image(opportunity_id, file)
    row.image_url = url
    if image_alt is not None:
        row.image_alt = image_alt
    row.updated_by = actor
    row.updated_at = datetime.now(timezone.utc)
    session.commit()
    return ImageUploadResponse(id=row.id, image_url=url, image_alt=row.image_alt)


@router.get(
    "/lookups/{table}",
    response_model=list[LookupValue],
    summary="List lookup values, including inactive",
    description="Admin list of one lookup table: categories, statuses, location_modes, funding_types, or eligibility_bases.",
)
def admin_list_lookups(table: str, session: Session = Depends(get_db)) -> list[LookupValue]:
    model = get_lookup_model(table)
    rows = list(session.scalars(select(model).order_by(model.sort_order, model.label)))
    return [serialize_lookup(row) for row in rows]


@router.post(
    "/lookups/{table}",
    response_model=LookupValue,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lookup value",
    description="Insert a lookup row. code must be unique within the table.",
)
def admin_create_lookup(table: str, payload: LookupWrite, session: Session = Depends(get_db)) -> LookupValue:
    model = get_lookup_model(table)
    if session.scalar(select(model).where(model.code == payload.code)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="That lookup code already exists.")
    values = payload.model_dump()
    if model is not Category:
        values.pop("description", None)
        values.pop("icon", None)
    row = model(**values)
    session.add(row)
    session.commit()
    session.refresh(row)
    return serialize_lookup(row)


@router.patch(
    "/lookups/{table}/{lookup_id}",
    response_model=LookupValue,
    summary="Update a lookup value",
    description="Patch label, code, sort order, active flag, and category description or icon.",
)
def admin_update_lookup(
    table: str,
    lookup_id: UUID,
    payload: LookupPatch,
    session: Session = Depends(get_db),
) -> LookupValue:
    model = get_lookup_model(table)
    row = get_lookup_or_404(session, model, lookup_id)
    data = payload.model_dump(exclude_unset=True)
    if model is not Category:
        data.pop("description", None)
        data.pop("icon", None)
    for key, value in data.items():
        setattr(row, key, value)
    session.commit()
    session.refresh(row)
    return serialize_lookup(row)


@router.delete(
    "/lookups/{table}/{lookup_id}",
    response_model=LookupValue,
    summary="Deactivate a lookup value",
    description=(
        "Lookup rows are not hard-deleted, because opportunities store foreign keys. "
        "This sets is_active to false so public filters hide the value."
    ),
)
def admin_delete_lookup(table: str, lookup_id: UUID, session: Session = Depends(get_db)) -> LookupValue:
    model = get_lookup_model(table)
    row = get_lookup_or_404(session, model, lookup_id)
    row.is_active = False
    session.commit()
    session.refresh(row)
    return serialize_lookup(row)


@router.post(
    "/reindex",
    response_model=ReindexResponse,
    summary="Recompute opportunity embeddings",
    description=(
        "Rebuild embeddings for every non-deleted opportunity. Uses Vercel AI Gateway with "
        "AI_GATEWAY_API_KEY or VERCEL_OIDC_TOKEN. If neither is set, the call succeeds and reports skipped rows."
    ),
)
def reindex(session: Session = Depends(get_db)) -> ReindexResponse:
    result = backfill_missing_embeddings(session, limit=200)
    # Also refresh rows that already have embeddings when the gateway is available.
    rows = list(
        session.scalars(
            select(Opportunity).options(*opportunity_load_options()).where(Opportunity.deleted_at.is_(None))
        ).unique()
    )
    updated = result["updated"]
    for row in rows:
        if row.embedding is None:
            continue
        if maybe_set_embedding(row):
            updated += 1
    session.commit()
    return ReindexResponse(
        attempted=len(rows),
        updated=updated,
        skipped=max(len(rows) - updated, 0),
        configured=embeddings_configured(),
    )
