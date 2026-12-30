"""MCP tools over the catalogue service layer."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import HTTPException
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_headers

from beyond_api.auth import resolve_admin_token
from beyond_api.catalogue import (
    create_opportunity_row,
    find_duplicate_matches,
    load_opportunity,
    public_search,
    serialize_rows,
    set_status,
    update_opportunity_row,
)
from beyond_api.db import get_session_factory
from beyond_api.lookups import list_lookup_rows, serialize_lookup
from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Opportunity, Status
from beyond_api.queries import opportunity_load_options, public_filters
from beyond_api.lifecycle import compute_is_open
from beyond_api.schemas import OpportunityPatch, OpportunityWrite
from beyond_api.serialize import serialize_opportunity
from sqlalchemy import select

mcp = FastMCP("Beyond Boundaries")


def _session():
    return get_session_factory()()


def _require_admin_from_headers() -> str:
    headers = get_http_headers(include={"authorization"})
    header = headers.get("authorization") or headers.get("Authorization") or ""
    if not header.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Admin MCP tools require a bearer token.")
    return resolve_admin_token(header.split(" ", 1)[1].strip()).actor


@mcp.tool
def search_opportunities(
    query: str,
    category: str | None = None,
    location_mode: str | None = None,
    funding_type: str | None = None,
    women_only: bool | None = None,
    age: int | None = None,
    student_class: int | None = None,
) -> dict[str, Any]:
    """Search open, published opportunities. Uses hybrid ranking when embeddings are available."""
    session = _session()
    try:
        rows, total, ranking = public_search(
            session,
            query,
            category=category,
            location_mode=location_mode,
            funding_type=funding_type,
            women_only=women_only,
            age=age,
            student_class=student_class,
        )
        return {"query": query, "ranking": ranking, "total": total, "items": serialize_rows(rows)}
    finally:
        session.close()


@mcp.tool
def get_opportunity(slug: str) -> dict[str, Any]:
    """Return one open published opportunity by slug. Closed or draft listings are hidden."""
    session = _session()
    try:
        row = session.scalar(
            select(Opportunity).options(*opportunity_load_options()).where(Opportunity.slug == slug)
        )
        if row is None or not compute_is_open(row):
            return {"error": "Opportunity not found."}
        return serialize_opportunity(row, public=True).model_dump(mode="json")
    finally:
        session.close()


@mcp.tool
def list_lookups() -> dict[str, Any]:
    """Return active lookup values for categories, statuses, locations, funding, and eligibility."""
    session = _session()
    try:
        return {
            "categories": [serialize_lookup(row).model_dump(mode="json") for row in list_lookup_rows(session, Category, active_only=True)],
            "statuses": [serialize_lookup(row).model_dump(mode="json") for row in list_lookup_rows(session, Status, active_only=True)],
            "location_modes": [serialize_lookup(row).model_dump(mode="json") for row in list_lookup_rows(session, LocationMode, active_only=True)],
            "funding_types": [serialize_lookup(row).model_dump(mode="json") for row in list_lookup_rows(session, FundingType, active_only=True)],
            "eligibility_bases": [serialize_lookup(row).model_dump(mode="json") for row in list_lookup_rows(session, EligibilityBasis, active_only=True)],
        }
    finally:
        session.close()


@mcp.tool
def find_duplicates(
    title: str | None = None,
    offered_by: str | None = None,
    official_url: str | None = None,
    application_url: str | None = None,
) -> dict[str, Any]:
    """Find catalogue rows that may duplicate a proposed opportunity.

    Matches partial titles, organiser names, official or application URLs, and
    embedding similarity when vectors are available. Admin only.
    """
    actor = _require_admin_from_headers()
    session = _session()
    try:
        items = find_duplicate_matches(
            session,
            title=title,
            offered_by=offered_by,
            official_url=official_url,
            application_url=application_url,
        )
        return {"actor": actor, "items": items}
    finally:
        session.close()


@mcp.tool
def create_opportunity_draft(
    slug: str,
    title: str,
    category_code: str,
    official_url: str,
    summary: str | None = None,
    description: str | None = None,
    offered_by: str | None = None,
    eligibility_notes: str | None = None,
    funding_type_code: str | None = None,
    country: str | None = None,
    tags: str | None = None,
) -> dict[str, Any]:
    """Create a draft opportunity. Drafts never appear on the public site. Admin only."""
    actor = _require_admin_from_headers()
    session = _session()
    try:
        row = create_opportunity_row(
            session,
            OpportunityWrite(
                slug=slug,
                title=title,
                category_code=category_code,
                status_code="draft",
                official_url=official_url,
                summary=summary,
                description=description,
                offered_by=offered_by,
                eligibility_notes=eligibility_notes,
                funding_type_code=funding_type_code,
                country=country,
                tags=tags,
            ),
            actor,
        )
        return serialize_opportunity(row).model_dump(mode="json")
    finally:
        session.close()


@mcp.tool
def update_opportunity(
    opportunity_id: str,
    title: str | None = None,
    summary: str | None = None,
    description: str | None = None,
    status_code: str | None = None,
    official_url: str | None = None,
    eligibility_notes: str | None = None,
    funding_amount: str | None = None,
    tags: str | None = None,
) -> dict[str, Any]:
    """Patch an opportunity by UUID. Admin only."""
    actor = _require_admin_from_headers()
    session = _session()
    try:
        row = update_opportunity_row(
            session,
            UUID(opportunity_id),
            OpportunityPatch(
                title=title,
                summary=summary,
                description=description,
                status_code=status_code,
                official_url=official_url,
                eligibility_notes=eligibility_notes,
                funding_amount=funding_amount,
                tags=tags,
            ),
            actor,
        )
        return serialize_opportunity(row).model_dump(mode="json")
    finally:
        session.close()


@mcp.tool
def publish_opportunity(opportunity_id: str) -> dict[str, Any]:
    """Publish an opportunity so it can appear publicly if it is still open. Admin only."""
    actor = _require_admin_from_headers()
    session = _session()
    try:
        row = set_status(session, UUID(opportunity_id), "published", actor)
        return serialize_opportunity(row).model_dump(mode="json")
    finally:
        session.close()


@mcp.tool
def archive_opportunity(opportunity_id: str) -> dict[str, Any]:
    """Archive an opportunity so public reads hide it. Admin only."""
    actor = _require_admin_from_headers()
    session = _session()
    try:
        row = set_status(session, UUID(opportunity_id), "archived", actor)
        return serialize_opportunity(row).model_dump(mode="json")
    finally:
        session.close()


# Imported for type checkers / unused public filter helper documentation.
_ = (load_opportunity, public_filters)
