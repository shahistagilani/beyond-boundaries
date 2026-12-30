"""Pydantic v2 request and response models with OpenAPI field descriptions."""

from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class LookupValue(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Stable unique identifier for this lookup row.")
    code: str = Field(description="Stable machine-readable code, such as scholarship or published.")
    label: str = Field(description="Human-readable label shown in the catalogue.")
    sort_order: int = Field(description="Display order; lower numbers appear first.")
    is_active: bool = Field(description="Inactive values stay in the database but are hidden from public filters.")
    description: str | None = Field(default=None, description="Optional longer explanation. Used by categories.")
    icon: str | None = Field(default=None, description="Optional icon key for the frontend illustration.")


class LookupWrite(BaseModel):
    code: str = Field(description="Stable unique code. Use lowercase snake_case.")
    label: str = Field(description="Human-readable label.")
    sort_order: int = Field(default=0, description="Display order; lower numbers appear first.")
    is_active: bool = Field(default=True, description="Whether public clients should offer this value.")
    description: str | None = Field(default=None, description="Optional description. Categories only.")
    icon: str | None = Field(default=None, description="Optional icon key. Categories only.")


class LookupPatch(BaseModel):
    code: str | None = Field(default=None, description="New stable code, if it must change.")
    label: str | None = Field(default=None, description="New human-readable label.")
    sort_order: int | None = Field(default=None, description="New display order.")
    is_active: bool | None = Field(default=None, description="Set false to hide the value from public filters.")
    description: str | None = Field(default=None, description="New description. Categories only.")
    icon: str | None = Field(default=None, description="New icon key. Categories only.")


class LookupsResponse(BaseModel):
    categories: list[LookupValue] = Field(description="Opportunity categories such as scholarship or internship.")
    statuses: list[LookupValue] = Field(description="Lifecycle statuses: draft, published, closed, archived.")
    location_modes: list[LookupValue] = Field(description="How the programme is attended: online, in person, or hybrid.")
    funding_types: list[LookupValue] = Field(description="Funding kinds such as fully funded, partial, or paid.")
    eligibility_bases: list[LookupValue] = Field(description="Whether selection is merit, need, both, or open.")


class OpportunityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Opportunity UUID.")
    slug: str = Field(description="URL slug used by the public site, unique across the catalogue.")
    title: str = Field(description="Public title of the opportunity.")
    summary: str | None = Field(description="Short catalogue summary.")
    description: str | None = Field(description="Longer description when one is stored.")
    offered_by: str | None = Field(description="Organiser name.")
    offered_by_details: str | None = Field(description="Extra organiser details.")
    official_url: str = Field(description="Official organiser page. Always present.")
    application_url: str | None = Field(description="Direct application URL when it differs from the official page.")
    category: LookupValue = Field(description="Category lookup value.")
    status: LookupValue = Field(description="Lifecycle status lookup value.")
    women_only: bool = Field(description="True when the opportunity is limited to women or girls.")
    is_rolling: bool = Field(description="True when applications are accepted on a rolling basis.")
    is_verified: bool = Field(description="True when an editor has checked the listing against an official source.")
    is_open: bool = Field(
        description=(
            "Computed flag. True when status is published, the row is not deleted, and the "
            "opportunity is still open: rolling, no confirmed deadline, or application_deadline "
            "on or after today in Asia/Kolkata."
        )
    )
    min_age: int | None = Field(description="Minimum age in years, if stated.")
    max_age: int | None = Field(description="Maximum age in years, if stated.")
    min_class: int | None = Field(description="Minimum Indian school class, if stated.")
    max_class: int | None = Field(description="Maximum Indian school class, if stated.")
    education_levels: str | None = Field(description="Free-text education levels, for example School, Undergraduate.")
    fields_of_study: str | None = Field(description="Free-text fields of study.")
    eligibility_basis: LookupValue | None = Field(description="Merit, need, both, or open, when known.")
    eligibility_notes: str | None = Field(description="Eligibility wording from the official source.")
    location_mode: LookupValue | None = Field(description="Online, in person, or hybrid, when known.")
    city: str | None = Field(description="City when the programme has a primary location.")
    country: str | None = Field(description="Country when the programme has a primary location.")
    funding_type: LookupValue | None = Field(description="Funding type lookup value.")
    funding_amount: str | None = Field(description="Free-text amount, including currency, when confirmed.")
    funding_notes: str | None = Field(description="Funding wording from the official source.")
    application_opens: date | None = Field(description="Date applications open, if confirmed.")
    application_deadline: date | None = Field(
        description="Last date to apply. Null means check the official site; the date was not confirmed."
    )
    program_start: date | None = Field(description="Programme start date, if confirmed.")
    program_end: date | None = Field(description="Programme end date, if confirmed.")
    timeline_notes: str | None = Field(description="Deadline or cycle notes, including Check official site.")
    image_url: str | None = Field(description="Banner image URL. Null means the site illustration is used.")
    image_alt: str | None = Field(description="Alt text for the banner image.")
    tags: str | None = Field(description="Free-text tags for search.")
    created_by: str = Field(description="Admin identifier that created the row.")
    updated_by: str | None = Field(description="Admin identifier that last updated the row.")
    created_at: datetime = Field(description="Creation timestamp.")
    updated_at: datetime = Field(description="Last update timestamp.")
    last_verified_at: datetime | None = Field(description="When the listing was last checked against an official source.")
    deleted_at: datetime | None = Field(description="Soft-delete timestamp. Public endpoints omit deleted rows.")


class OpportunityPublic(BaseModel):
    """Student-facing opportunity payload. Editor audit fields are not included."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(description="Opportunity UUID.")
    slug: str = Field(description="URL slug used by the public site, unique across the catalogue.")
    title: str = Field(description="Public title of the opportunity.")
    summary: str | None = Field(description="Short catalogue summary.")
    description: str | None = Field(description="Longer description when one is stored.")
    offered_by: str | None = Field(description="Organiser name.")
    offered_by_details: str | None = Field(description="Extra organiser details.")
    official_url: str = Field(description="Official organiser page. Always present.")
    application_url: str | None = Field(description="Direct application URL when it differs from the official page.")
    category: LookupValue = Field(description="Category lookup value.")
    status: LookupValue = Field(description="Lifecycle status lookup value.")
    women_only: bool = Field(description="True when the opportunity is limited to women or girls.")
    is_rolling: bool = Field(description="True when applications are accepted on a rolling basis.")
    is_verified: bool = Field(description="True when an editor has checked the listing against an official source.")
    is_open: bool = Field(
        description=(
            "Computed flag. True when status is published, the row is not deleted, and the "
            "opportunity is still open: rolling, no confirmed deadline, or application_deadline "
            "on or after today in Asia/Kolkata."
        )
    )
    min_age: int | None = Field(description="Minimum age in years, if stated.")
    max_age: int | None = Field(description="Maximum age in years, if stated.")
    min_class: int | None = Field(description="Minimum Indian school class, if stated.")
    max_class: int | None = Field(description="Maximum Indian school class, if stated.")
    education_levels: str | None = Field(description="Free-text education levels, for example School, Undergraduate.")
    fields_of_study: str | None = Field(description="Free-text fields of study.")
    eligibility_basis: LookupValue | None = Field(description="Merit, need, both, or open, when known.")
    eligibility_notes: str | None = Field(description="Eligibility wording from the official source.")
    location_mode: LookupValue | None = Field(description="Online, in person, or hybrid, when known.")
    city: str | None = Field(description="City when the programme has a primary location.")
    country: str | None = Field(description="Country when the programme has a primary location.")
    funding_type: LookupValue | None = Field(description="Funding type lookup value.")
    funding_amount: str | None = Field(description="Free-text amount, including currency, when confirmed.")
    funding_notes: str | None = Field(description="Funding wording from the official source.")
    application_opens: date | None = Field(description="Date applications open, if confirmed.")
    application_deadline: date | None = Field(
        description="Last date to apply. Null means check the official site; the date was not confirmed."
    )
    program_start: date | None = Field(description="Programme start date, if confirmed.")
    program_end: date | None = Field(description="Programme end date, if confirmed.")
    timeline_notes: str | None = Field(description="Deadline or cycle notes, including Check official site.")
    image_url: str | None = Field(description="Banner image URL. Null means the site illustration is used.")
    image_alt: str | None = Field(description="Alt text for the banner image.")
    tags: str | None = Field(description="Free-text tags for search.")
    created_at: datetime = Field(description="Creation timestamp.")
    updated_at: datetime = Field(description="Last update timestamp.")
    last_verified_at: datetime | None = Field(description="When the listing was last checked against an official source.")


class OpportunityListResponse(BaseModel):
    items: list[OpportunityOut] = Field(description="Page of opportunities.")
    total: int = Field(description="Total matching rows before paging.")
    page: int = Field(description="1-based page number.")
    page_size: int = Field(description="Number of items requested per page.")


class OpportunitySearchResponse(OpportunityListResponse):
    query: str = Field(description="The natural-language query that was ranked.")
    ranking: str = Field(description="hybrid when embeddings and keyword rank were combined, otherwise full_text.")


class OpportunityPublicListResponse(BaseModel):
    items: list[OpportunityPublic] = Field(description="Page of public opportunities.")
    total: int = Field(description="Total matching rows before paging.")
    page: int = Field(description="1-based page number.")
    page_size: int = Field(description="Number of items requested per page.")


class OpportunityPublicSearchResponse(OpportunityPublicListResponse):
    query: str = Field(description="The natural-language query that was ranked.")
    ranking: str = Field(description="hybrid when embeddings and keyword rank were combined, otherwise full_text.")


class BrowseCount(BaseModel):
    code: str = Field(description="Filter value to put in the Explore URL.")
    label: str = Field(description="Chip label shown on the Explore landing page.")
    count: int = Field(description="Number of active published opportunities in this chip.")


class BrowseCountsResponse(BaseModel):
    kind: list[BrowseCount] = Field(description="Counts by category.")
    mode: list[BrowseCount] = Field(description="Counts by location mode.")
    funding: list[BrowseCount] = Field(description="Counts by funding group.")
    who: list[BrowseCount] = Field(description="Counts by who the opportunity is for.")
    deadline: list[BrowseCount] = Field(description="Counts by deadline window.")


class OpportunityWrite(BaseModel):
    slug: str = Field(description="Unique URL slug.")
    title: str = Field(description="Public title.")
    category_code: str = Field(description="Category lookup code, such as scholarship.")
    status_code: str = Field(default="draft", description="Status lookup code. Defaults to draft.")
    official_url: str = Field(description="Official organiser URL.")
    created_by: str | None = Field(default=None, description="Admin identifier. Defaults to admin.")
    women_only: bool = Field(default=False, description="Limit to women or girls.")
    is_rolling: bool = Field(default=False, description="Rolling applications.")
    is_verified: bool = Field(default=False, description="Editor has verified the listing.")
    summary: str | None = Field(default=None, description="Short summary.")
    description: str | None = Field(default=None, description="Longer description.")
    offered_by: str | None = Field(default=None, description="Organiser name.")
    offered_by_details: str | None = Field(default=None, description="Organiser details.")
    min_age: int | None = Field(default=None, description="Minimum age.")
    max_age: int | None = Field(default=None, description="Maximum age.")
    min_class: int | None = Field(default=None, description="Minimum class.")
    max_class: int | None = Field(default=None, description="Maximum class.")
    education_levels: str | None = Field(default=None, description="Free-text education levels.")
    fields_of_study: str | None = Field(default=None, description="Free-text fields of study.")
    eligibility_basis_code: str | None = Field(default=None, description="Eligibility basis lookup code.")
    eligibility_notes: str | None = Field(default=None, description="Eligibility notes.")
    location_mode_code: str | None = Field(default=None, description="Location mode lookup code.")
    city: str | None = Field(default=None, description="City.")
    country: str | None = Field(default=None, description="Country.")
    funding_type_code: str | None = Field(default=None, description="Funding type lookup code.")
    funding_amount: str | None = Field(default=None, description="Free-text funding amount.")
    funding_notes: str | None = Field(default=None, description="Funding notes.")
    application_opens: date | None = Field(default=None, description="Opening date.")
    application_deadline: date | None = Field(default=None, description="Deadline. Null means check the official site.")
    program_start: date | None = Field(default=None, description="Programme start.")
    program_end: date | None = Field(default=None, description="Programme end.")
    timeline_notes: str | None = Field(default=None, description="Timeline notes.")
    application_url: str | None = Field(default=None, description="Application URL.")
    image_url: str | None = Field(default=None, description="Image URL.")
    image_alt: str | None = Field(default=None, description="Image alt text.")
    tags: str | None = Field(default=None, description="Free-text tags.")
    last_verified_at: datetime | None = Field(default=None, description="Last verification timestamp.")


class OpportunityPatch(BaseModel):
    slug: str | None = Field(default=None, description="New unique slug.")
    title: str | None = Field(default=None, description="New title.")
    category_code: str | None = Field(default=None, description="New category code.")
    status_code: str | None = Field(default=None, description="New status code.")
    official_url: str | None = Field(default=None, description="New official URL.")
    women_only: bool | None = Field(default=None, description="Women-only flag.")
    is_rolling: bool | None = Field(default=None, description="Rolling flag.")
    is_verified: bool | None = Field(default=None, description="Verified flag.")
    summary: str | None = Field(default=None, description="Summary.")
    description: str | None = Field(default=None, description="Description.")
    offered_by: str | None = Field(default=None, description="Organiser name.")
    offered_by_details: str | None = Field(default=None, description="Organiser details.")
    min_age: int | None = Field(default=None, description="Minimum age.")
    max_age: int | None = Field(default=None, description="Maximum age.")
    min_class: int | None = Field(default=None, description="Minimum class.")
    max_class: int | None = Field(default=None, description="Maximum class.")
    education_levels: str | None = Field(default=None, description="Education levels.")
    fields_of_study: str | None = Field(default=None, description="Fields of study.")
    eligibility_basis_code: str | None = Field(default=None, description="Eligibility basis code.")
    eligibility_notes: str | None = Field(default=None, description="Eligibility notes.")
    location_mode_code: str | None = Field(default=None, description="Location mode code.")
    city: str | None = Field(default=None, description="City.")
    country: str | None = Field(default=None, description="Country.")
    funding_type_code: str | None = Field(default=None, description="Funding type code.")
    funding_amount: str | None = Field(default=None, description="Funding amount.")
    funding_notes: str | None = Field(default=None, description="Funding notes.")
    application_opens: date | None = Field(default=None, description="Opening date.")
    application_deadline: date | None = Field(default=None, description="Deadline.")
    program_start: date | None = Field(default=None, description="Programme start.")
    program_end: date | None = Field(default=None, description="Programme end.")
    timeline_notes: str | None = Field(default=None, description="Timeline notes.")
    application_url: str | None = Field(default=None, description="Application URL.")
    image_url: str | None = Field(default=None, description="Image URL.")
    image_alt: str | None = Field(default=None, description="Image alt text.")
    tags: str | None = Field(default=None, description="Tags.")
    last_verified_at: datetime | None = Field(default=None, description="Last verification timestamp.")
    updated_by: str | None = Field(default=None, description="Admin identifier performing the update.")


class ImageUploadResponse(BaseModel):
    id: UUID = Field(description="Opportunity UUID.")
    image_url: str = Field(description="Public Vercel Blob URL stored on the opportunity.")
    image_alt: str | None = Field(description="Alt text stored with the image.")


class ReindexResponse(BaseModel):
    attempted: int = Field(description="Opportunities considered for reindexing.")
    updated: int = Field(description="Opportunities whose embeddings were stored.")
    skipped: int = Field(description="Opportunities left unchanged because embeddings were unavailable.")
    configured: bool = Field(description="Whether an AI Gateway credential was present.")


class HealthResponse(BaseModel):
    ok: bool = Field(description="True when the API process is running.")
    database: bool = Field(description="True when a simple database query succeeded.")


# Imported only so OpenAPI can mention URL types if a future field needs them.
_ = HttpUrl
