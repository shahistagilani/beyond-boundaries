"""Add table and column comments for the catalogue schema.

Revision ID: 002_schema_comments
Revises: 001_initial
Create Date: 2026-12-29
"""

from typing import Sequence, Union

from alembic import op

revision: str = "002_schema_comments"
down_revision: Union[str, Sequence[str], None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

COMMENTS = [
    ("TABLE", "categories", "Lookup of opportunity categories such as scholarship or internship."),
    ("COLUMN", "categories.id", "Primary key."),
    ("COLUMN", "categories.code", "Stable unique machine-readable code."),
    ("COLUMN", "categories.label", "Human-readable label."),
    ("COLUMN", "categories.sort_order", "Display order; lower numbers appear first."),
    ("COLUMN", "categories.is_active", "Inactive values stay stored but are hidden from public filters."),
    ("COLUMN", "categories.description", "Optional longer explanation."),
    ("COLUMN", "categories.icon", "Optional icon key for the frontend illustration."),
    ("TABLE", "statuses", "Lookup of lifecycle statuses: draft, published, closed, archived."),
    ("COLUMN", "statuses.id", "Primary key."),
    ("COLUMN", "statuses.code", "Stable unique machine-readable code."),
    ("COLUMN", "statuses.label", "Human-readable label."),
    ("COLUMN", "statuses.sort_order", "Display order; lower numbers appear first."),
    ("COLUMN", "statuses.is_active", "Inactive values stay stored but are hidden from public filters."),
    ("TABLE", "location_modes", "Lookup of attendance modes: online, in_person, hybrid."),
    ("COLUMN", "location_modes.id", "Primary key."),
    ("COLUMN", "location_modes.code", "Stable unique machine-readable code."),
    ("COLUMN", "location_modes.label", "Human-readable label."),
    ("COLUMN", "location_modes.sort_order", "Display order; lower numbers appear first."),
    ("COLUMN", "location_modes.is_active", "Inactive values stay stored but are hidden from public filters."),
    ("TABLE", "funding_types", "Lookup of funding kinds such as fully_funded, partial, or paid."),
    ("COLUMN", "funding_types.id", "Primary key."),
    ("COLUMN", "funding_types.code", "Stable unique machine-readable code."),
    ("COLUMN", "funding_types.label", "Human-readable label."),
    ("COLUMN", "funding_types.sort_order", "Display order; lower numbers appear first."),
    ("COLUMN", "funding_types.is_active", "Inactive values stay stored but are hidden from public filters."),
    ("TABLE", "eligibility_bases", "Lookup of selection bases: merit, need, merit_and_need, open."),
    ("COLUMN", "eligibility_bases.id", "Primary key."),
    ("COLUMN", "eligibility_bases.code", "Stable unique machine-readable code."),
    ("COLUMN", "eligibility_bases.label", "Human-readable label."),
    ("COLUMN", "eligibility_bases.sort_order", "Display order; lower numbers appear first."),
    ("COLUMN", "eligibility_bases.is_active", "Inactive values stay stored but are hidden from public filters."),
    ("TABLE", "opportunities", "One row per learning opportunity. Soft-deleted with deleted_at."),
    ("COLUMN", "opportunities.id", "Primary key."),
    ("COLUMN", "opportunities.slug", "Unique URL slug used by the public site."),
    ("COLUMN", "opportunities.title", "Public title."),
    ("COLUMN", "opportunities.category_id", "Required category lookup."),
    ("COLUMN", "opportunities.status_id", "Required status lookup."),
    ("COLUMN", "opportunities.official_url", "Official organiser page."),
    ("COLUMN", "opportunities.created_by", "Admin identifier that created the row."),
    ("COLUMN", "opportunities.created_at", "Creation timestamp."),
    ("COLUMN", "opportunities.updated_at", "Last update timestamp."),
    ("COLUMN", "opportunities.women_only", "True when limited to women or girls."),
    ("COLUMN", "opportunities.is_rolling", "True when applications are accepted on a rolling basis."),
    ("COLUMN", "opportunities.is_verified", "True when an editor checked the listing against an official source."),
    ("COLUMN", "opportunities.summary", "Short catalogue summary."),
    ("COLUMN", "opportunities.description", "Longer description."),
    ("COLUMN", "opportunities.offered_by", "Organiser name."),
    ("COLUMN", "opportunities.offered_by_details", "Extra organiser details."),
    ("COLUMN", "opportunities.min_age", "Minimum age in years, if stated."),
    ("COLUMN", "opportunities.max_age", "Maximum age in years, if stated."),
    ("COLUMN", "opportunities.min_class", "Minimum Indian school class, if stated."),
    ("COLUMN", "opportunities.max_class", "Maximum Indian school class, if stated."),
    ("COLUMN", "opportunities.education_levels", "Free-text education levels."),
    ("COLUMN", "opportunities.fields_of_study", "Free-text fields of study."),
    ("COLUMN", "opportunities.eligibility_basis_id", "Optional eligibility basis lookup."),
    ("COLUMN", "opportunities.eligibility_notes", "Eligibility wording from the official source."),
    ("COLUMN", "opportunities.location_mode_id", "Optional location mode lookup."),
    ("COLUMN", "opportunities.city", "Primary city, if known."),
    ("COLUMN", "opportunities.country", "Primary country, if known."),
    ("COLUMN", "opportunities.funding_type_id", "Optional funding type lookup."),
    ("COLUMN", "opportunities.funding_amount", "Free-text amount, including currency, when confirmed."),
    ("COLUMN", "opportunities.funding_notes", "Funding wording from the official source."),
    ("COLUMN", "opportunities.application_opens", "Date applications open, if confirmed."),
    ("COLUMN", "opportunities.application_deadline", "Last date to apply. Null means check the official site."),
    ("COLUMN", "opportunities.program_start", "Programme start date, if confirmed."),
    ("COLUMN", "opportunities.program_end", "Programme end date, if confirmed."),
    ("COLUMN", "opportunities.timeline_notes", "Deadline or cycle notes."),
    ("COLUMN", "opportunities.application_url", "Direct application URL when it differs from the official page."),
    ("COLUMN", "opportunities.image_url", "Banner image URL."),
    ("COLUMN", "opportunities.image_alt", "Alt text for the banner image."),
    ("COLUMN", "opportunities.tags", "Free-text tags for search."),
    ("COLUMN", "opportunities.updated_by", "Admin identifier that last updated the row."),
    ("COLUMN", "opportunities.last_verified_at", "When the listing was last checked against an official source."),
    ("COLUMN", "opportunities.deleted_at", "Soft-delete timestamp. Public reads omit deleted rows."),
    ("COLUMN", "opportunities.search_vector", "Generated full-text search vector."),
    ("COLUMN", "opportunities.embedding", "Nullable pgvector embedding filled after save."),
]


def upgrade() -> None:
    for kind, name, comment in COMMENTS:
        escaped = comment.replace("'", "''")
        op.execute(f"COMMENT ON {kind} {name} IS '{escaped}'")


def downgrade() -> None:
    for kind, name, _comment in COMMENTS:
        op.execute(f"COMMENT ON {kind} {name} IS NULL")
