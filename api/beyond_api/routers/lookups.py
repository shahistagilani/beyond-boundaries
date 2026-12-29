"""Public lookup endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from beyond_api.db import get_db
from beyond_api.lookups import list_lookup_rows, serialize_lookup
from beyond_api.models import Category, EligibilityBasis, FundingType, LocationMode, Status
from beyond_api.schemas import LookupsResponse

router = APIRouter(tags=["lookups"])


@router.get(
    "/lookups",
    response_model=LookupsResponse,
    summary="List lookup tables",
    description=(
        "Return every active lookup table used by opportunity filters: categories, statuses, "
        "location modes, funding types, and eligibility bases. Agents should call this before "
        "filtering so they use stable codes rather than guessed labels."
    ),
)
def get_lookups(session: Session = Depends(get_db)) -> LookupsResponse:
    return LookupsResponse(
        categories=[serialize_lookup(row) for row in list_lookup_rows(session, Category, active_only=True)],
        statuses=[serialize_lookup(row) for row in list_lookup_rows(session, Status, active_only=True)],
        location_modes=[
            serialize_lookup(row) for row in list_lookup_rows(session, LocationMode, active_only=True)
        ],
        funding_types=[serialize_lookup(row) for row in list_lookup_rows(session, FundingType, active_only=True)],
        eligibility_bases=[
            serialize_lookup(row) for row in list_lookup_rows(session, EligibilityBasis, active_only=True)
        ],
    )
