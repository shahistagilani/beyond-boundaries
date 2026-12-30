"""SQLAlchemy models for lookups and opportunities.

The schema uses lookup tables instead of enums, free-text instead of arrays,
and foreign keys on the opportunity row instead of join tables.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    Computed,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import TSVECTOR, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class LookupMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )


class Category(LookupMixin, Base):
    __tablename__ = "categories"

    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str | None] = mapped_column(Text, nullable=True)


class Status(LookupMixin, Base):
    __tablename__ = "statuses"


class LocationMode(LookupMixin, Base):
    __tablename__ = "location_modes"


class FundingType(LookupMixin, Base):
    __tablename__ = "funding_types"


class EligibilityBasis(LookupMixin, Base):
    __tablename__ = "eligibility_bases"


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


class Opportunity(Base):
    __tablename__ = "opportunities"
    __table_args__ = (UniqueConstraint("slug", name="uq_opportunities_slug"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("categories.id"), nullable=False
    )
    status_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("statuses.id"), nullable=False
    )
    official_url: Mapped[str] = mapped_column(Text, nullable=False)
    official_url_normalized: Mapped[str | None] = mapped_column(
        Text,
        Computed("normalize_opportunity_url(official_url)", persisted=True),
        nullable=True,
    )
    created_by: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
    women_only: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    is_rolling: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=text("false")
    )

    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    offered_by: Mapped[str | None] = mapped_column(Text, nullable=True)
    offered_by_details: Mapped[str | None] = mapped_column(Text, nullable=True)

    min_age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    min_class: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_class: Mapped[int | None] = mapped_column(Integer, nullable=True)
    education_levels: Mapped[str | None] = mapped_column(Text, nullable=True)
    fields_of_study: Mapped[str | None] = mapped_column(Text, nullable=True)
    eligibility_basis_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("eligibility_bases.id"), nullable=True
    )
    eligibility_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    location_mode_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("location_modes.id"), nullable=True
    )
    city: Mapped[str | None] = mapped_column(Text, nullable=True)
    country: Mapped[str | None] = mapped_column(Text, nullable=True)

    funding_type_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("funding_types.id"), nullable=True
    )
    funding_amount: Mapped[str | None] = mapped_column(Text, nullable=True)
    funding_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    application_opens: Mapped[date | None] = mapped_column(Date, nullable=True)
    application_deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    program_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    program_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    timeline_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    application_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_alt: Mapped[str | None] = mapped_column(Text, nullable=True)
    tags: Mapped[str | None] = mapped_column(Text, nullable=True)

    updated_by: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    search_vector: Mapped[str | None] = mapped_column(
        TSVECTOR,
        Computed(SEARCH_VECTOR_SQL, persisted=True),
        nullable=True,
    )
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)

    category: Mapped[Category] = relationship()
    status: Mapped[Status] = relationship()
    eligibility_basis: Mapped[EligibilityBasis | None] = relationship()
    location_mode: Mapped[LocationMode | None] = relationship()
    funding_type: Mapped[FundingType | None] = relationship()
