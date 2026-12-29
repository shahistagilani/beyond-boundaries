"""Lookup table registry and helpers."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Status
from beyond_api.schemas import LookupValue

LOOKUP_MODELS: dict[str, type[Any]] = {
    "categories": Category,
    "statuses": Status,
    "location_modes": LocationMode,
    "funding_types": FundingType,
    "eligibility_bases": EligibilityBasis,
}


def get_lookup_model(table: str) -> type[Any]:
    model = LOOKUP_MODELS.get(table)
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown lookup table '{table}'.",
        )
    return model


def lookup_by_code(session: Session, model: type[Any], code: str) -> Any:
    row = session.scalar(select(model).where(model.code == code))
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown {model.__tablename__} code '{code}'.",
        )
    return row


def serialize_lookup(row: Any) -> LookupValue:
    return LookupValue(
        id=row.id,
        code=row.code,
        label=row.label,
        sort_order=row.sort_order,
        is_active=row.is_active,
        description=getattr(row, "description", None),
        icon=getattr(row, "icon", None),
    )


def list_lookup_rows(session: Session, model: type[Any], *, active_only: bool) -> list[Any]:
    stmt = select(model).order_by(model.sort_order, model.label)
    if active_only:
        stmt = stmt.where(model.is_active.is_(True))
    return list(session.scalars(stmt))


def get_lookup_or_404(session: Session, model: type[Any], lookup_id: UUID) -> Any:
    row = session.get(model, lookup_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lookup value not found.")
    return row
