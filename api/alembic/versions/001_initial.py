"""Initial lookups and opportunities schema.

Revision ID: 001_initial
Revises:
Create Date: 2026-12-29
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql

revision: str = "001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SEARCH_VECTOR_SQL = """
setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
setweight(to_tsvector('english', coalesce(summary, '')), 'B') ||
setweight(to_tsvector('english', coalesce(description, '')), 'C') ||
setweight(to_tsvector('english', coalesce(offered_by, '')), 'B') ||
setweight(to_tsvector('english', coalesce(education_levels, '')), 'C') ||
setweight(to_tsvector('english', coalesce(fields_of_study, '')), 'C') ||
setweight(to_tsvector('english', coalesce(eligibility_notes, '')), 'C') ||
setweight(to_tsvector('english', coalesce(funding_amount, '')), 'C') ||
setweight(to_tsvector('english', coalesce(funding_notes, '')), 'C') ||
setweight(to_tsvector('english', coalesce(city, '')), 'C') ||
setweight(to_tsvector('english', coalesce(country, '')), 'C') ||
setweight(to_tsvector('english', coalesce(tags, '')), 'B')
"""


def _lookup_columns(*, category: bool = False) -> list[sa.Column]:
    columns = [
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("label", sa.Text(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    ]
    if category:
        columns.extend(
            [
                sa.Column("description", sa.Text(), nullable=True),
                sa.Column("icon", sa.Text(), nullable=True),
            ]
        )
    return columns


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    op.create_table("categories", *_lookup_columns(category=True), sa.UniqueConstraint("code", name="uq_categories_code"))
    op.create_table("statuses", *_lookup_columns(), sa.UniqueConstraint("code", name="uq_statuses_code"))
    op.create_table("location_modes", *_lookup_columns(), sa.UniqueConstraint("code", name="uq_location_modes_code"))
    op.create_table("funding_types", *_lookup_columns(), sa.UniqueConstraint("code", name="uq_funding_types_code"))
    op.create_table(
        "eligibility_bases", *_lookup_columns(), sa.UniqueConstraint("code", name="uq_eligibility_bases_code")
    )

    op.create_table(
        "opportunities",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("categories.id"), nullable=False),
        sa.Column("status_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("statuses.id"), nullable=False),
        sa.Column("official_url", sa.Text(), nullable=False),
        sa.Column("created_by", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("women_only", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_rolling", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("offered_by", sa.Text(), nullable=True),
        sa.Column("offered_by_details", sa.Text(), nullable=True),
        sa.Column("min_age", sa.Integer(), nullable=True),
        sa.Column("max_age", sa.Integer(), nullable=True),
        sa.Column("min_class", sa.Integer(), nullable=True),
        sa.Column("max_class", sa.Integer(), nullable=True),
        sa.Column("education_levels", sa.Text(), nullable=True),
        sa.Column("fields_of_study", sa.Text(), nullable=True),
        sa.Column(
            "eligibility_basis_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("eligibility_bases.id"),
            nullable=True,
        ),
        sa.Column("eligibility_notes", sa.Text(), nullable=True),
        sa.Column("location_mode_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("location_modes.id"), nullable=True),
        sa.Column("city", sa.Text(), nullable=True),
        sa.Column("country", sa.Text(), nullable=True),
        sa.Column("funding_type_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("funding_types.id"), nullable=True),
        sa.Column("funding_amount", sa.Text(), nullable=True),
        sa.Column("funding_notes", sa.Text(), nullable=True),
        sa.Column("application_opens", sa.Date(), nullable=True),
        sa.Column("application_deadline", sa.Date(), nullable=True),
        sa.Column("program_start", sa.Date(), nullable=True),
        sa.Column("program_end", sa.Date(), nullable=True),
        sa.Column("timeline_notes", sa.Text(), nullable=True),
        sa.Column("application_url", sa.Text(), nullable=True),
        sa.Column("image_url", sa.Text(), nullable=True),
        sa.Column("image_alt", sa.Text(), nullable=True),
        sa.Column("tags", sa.Text(), nullable=True),
        sa.Column("updated_by", sa.Text(), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("search_vector", postgresql.TSVECTOR(), sa.Computed(SEARCH_VECTOR_SQL, persisted=True), nullable=True),
        sa.Column("embedding", Vector(1536), nullable=True),
        sa.UniqueConstraint("slug", name="uq_opportunities_slug"),
    )
    op.create_index("ix_opportunities_status_id", "opportunities", ["status_id"])
    op.create_index("ix_opportunities_category_id", "opportunities", ["category_id"])
    op.create_index("ix_opportunities_deadline", "opportunities", ["application_deadline"])
    op.execute("CREATE INDEX ix_opportunities_search_vector ON opportunities USING GIN (search_vector)")
    op.execute(
        "CREATE INDEX ix_opportunities_embedding ON opportunities USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.drop_table("opportunities")
    op.drop_table("eligibility_bases")
    op.drop_table("funding_types")
    op.drop_table("location_modes")
    op.drop_table("statuses")
    op.drop_table("categories")
