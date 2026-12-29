"""Active-opportunity rules shared by public reads and the computed is_open flag."""

from __future__ import annotations

from datetime import date

from sqlalchemy import or_

from beyond_api.models import Opportunity
from beyond_api.time import india_today


def still_open_clause(today: date | None = None):
    """SQL clause: rolling, unknown deadline, or deadline on/after India today."""
    day = today or india_today()
    return or_(
        Opportunity.is_rolling.is_(True),
        Opportunity.application_deadline.is_(None),
        Opportunity.application_deadline >= day,
    )


def compute_is_open(row: Opportunity, today: date | None = None) -> bool:
    """True when a public visitor should be able to see and apply to this row."""
    if row.deleted_at is not None:
        return False
    status_code = row.status.code if row.status is not None else None
    if status_code != "published":
        return False
    if row.is_rolling or row.application_deadline is None:
        return True
    return row.application_deadline >= (today or india_today())
