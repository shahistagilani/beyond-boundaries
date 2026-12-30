"""Convert ORM opportunities into API responses."""

from beyond_api.lifecycle import compute_is_open
from beyond_api.lookups import serialize_lookup
from beyond_api.models import Opportunity
from beyond_api.schemas import OpportunityOut, OpportunityPublic


def _opportunity_fields(row: Opportunity) -> dict:
    return {
        "id": row.id,
        "slug": row.slug,
        "title": row.title,
        "summary": row.summary,
        "description": row.description,
        "offered_by": row.offered_by,
        "offered_by_details": row.offered_by_details,
        "official_url": row.official_url,
        "application_url": row.application_url,
        "category": serialize_lookup(row.category),
        "status": serialize_lookup(row.status),
        "women_only": row.women_only,
        "is_rolling": row.is_rolling,
        "is_verified": row.is_verified,
        "is_open": compute_is_open(row),
        "min_age": row.min_age,
        "max_age": row.max_age,
        "min_class": row.min_class,
        "max_class": row.max_class,
        "education_levels": row.education_levels,
        "fields_of_study": row.fields_of_study,
        "eligibility_basis": serialize_lookup(row.eligibility_basis) if row.eligibility_basis else None,
        "eligibility_notes": row.eligibility_notes,
        "location_mode": serialize_lookup(row.location_mode) if row.location_mode else None,
        "city": row.city,
        "country": row.country,
        "funding_type": serialize_lookup(row.funding_type) if row.funding_type else None,
        "funding_amount": row.funding_amount,
        "funding_notes": row.funding_notes,
        "application_opens": row.application_opens,
        "application_deadline": row.application_deadline,
        "program_start": row.program_start,
        "program_end": row.program_end,
        "timeline_notes": row.timeline_notes,
        "image_url": row.image_url,
        "image_alt": row.image_alt,
        "tags": row.tags,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
        "last_verified_at": row.last_verified_at,
    }


def serialize_opportunity(row: Opportunity, *, public: bool = False) -> OpportunityOut | OpportunityPublic:
    fields = _opportunity_fields(row)
    if public:
        return OpportunityPublic(**fields)
    return OpportunityOut(
        **fields,
        created_by=row.created_by,
        updated_by=row.updated_by,
        deleted_at=row.deleted_at,
    )
