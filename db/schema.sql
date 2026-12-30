-- Beyond Boundaries catalogue schema.
--
-- This file is the plain-SQL snapshot of the Postgres schema created by the
-- Alembic migrations in api/alembic/versions. It can recreate the database
-- without Alembic.
--
-- Apply:
--   psql "$DATABASE_URL" -f db/schema.sql
--
-- Then seed lookups and the original catalogue if needed:
--   psql "$DATABASE_URL" -f db/seed_lookups.sql
--   psql "$DATABASE_URL" -f db/seed_opportunities.sql
--
-- Regenerating:
--   scripts/dump_schema.sh
--
-- schema.sql must be regenerated whenever a migration is added.
-- Alembic remains the source of truth for application deploys.

--
-- PostgreSQL database dump
--

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;

--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';

--
-- Name: vector; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;

--
-- Name: EXTENSION vector; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION vector IS 'vector data type and ivfflat and hnsw access methods';

--
-- Name: normalize_opportunity_url(text); Type: FUNCTION; Schema: public; Owner: -
--

CREATE FUNCTION public.normalize_opportunity_url(url text) RETURNS text
    LANGUAGE plpgsql IMMUTABLE
    AS $_$
        DECLARE
            raw text;
            host text;
            path text;
        BEGIN
            IF url IS NULL OR btrim(url) = '' THEN
                RETURN NULL;
            END IF;
            raw := btrim(url);
            raw := regexp_replace(raw, '^https?://', '', 'i');
            raw := split_part(raw, '#', 1);
            raw := split_part(raw, '?', 1);
            host := lower(split_part(raw, '/', 1));
            IF host LIKE 'www.%' THEN
                host := substr(host, 5);
            END IF;
            path := substr(raw, length(split_part(raw, '/', 1)) + 1);
            path := regexp_replace(path, '/+$', '');
            IF host = '' THEN
                RETURN lower(regexp_replace(btrim(url), '/+$', ''));
            END IF;
            RETURN host || path;
        END;
        $_$;

--
-- Name: categories; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.categories (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code text NOT NULL,
    label text NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    description text,
    icon text
);

--
-- Name: TABLE categories; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.categories IS 'Lookup of opportunity categories such as scholarship or internship.';

--
-- Name: COLUMN categories.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.id IS 'Primary key.';

--
-- Name: COLUMN categories.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.code IS 'Stable unique machine-readable code.';

--
-- Name: COLUMN categories.label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.label IS 'Human-readable label.';

--
-- Name: COLUMN categories.sort_order; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.sort_order IS 'Display order; lower numbers appear first.';

--
-- Name: COLUMN categories.is_active; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.is_active IS 'Inactive values stay stored but are hidden from public filters.';

--
-- Name: COLUMN categories.description; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.description IS 'Optional longer explanation.';

--
-- Name: COLUMN categories.icon; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.categories.icon IS 'Optional icon key for the frontend illustration.';

--
-- Name: eligibility_bases; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.eligibility_bases (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code text NOT NULL,
    label text NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

--
-- Name: TABLE eligibility_bases; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.eligibility_bases IS 'Lookup of selection bases: merit, need, merit_and_need, open.';

--
-- Name: COLUMN eligibility_bases.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.eligibility_bases.id IS 'Primary key.';

--
-- Name: COLUMN eligibility_bases.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.eligibility_bases.code IS 'Stable unique machine-readable code.';

--
-- Name: COLUMN eligibility_bases.label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.eligibility_bases.label IS 'Human-readable label.';

--
-- Name: COLUMN eligibility_bases.sort_order; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.eligibility_bases.sort_order IS 'Display order; lower numbers appear first.';

--
-- Name: COLUMN eligibility_bases.is_active; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.eligibility_bases.is_active IS 'Inactive values stay stored but are hidden from public filters.';

--
-- Name: funding_types; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.funding_types (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code text NOT NULL,
    label text NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

--
-- Name: TABLE funding_types; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.funding_types IS 'Lookup of funding kinds such as fully_funded, partial, or paid.';

--
-- Name: COLUMN funding_types.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.funding_types.id IS 'Primary key.';

--
-- Name: COLUMN funding_types.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.funding_types.code IS 'Stable unique machine-readable code.';

--
-- Name: COLUMN funding_types.label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.funding_types.label IS 'Human-readable label.';

--
-- Name: COLUMN funding_types.sort_order; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.funding_types.sort_order IS 'Display order; lower numbers appear first.';

--
-- Name: COLUMN funding_types.is_active; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.funding_types.is_active IS 'Inactive values stay stored but are hidden from public filters.';

--
-- Name: location_modes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.location_modes (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code text NOT NULL,
    label text NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

--
-- Name: TABLE location_modes; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.location_modes IS 'Lookup of attendance modes: online, in_person, hybrid.';

--
-- Name: COLUMN location_modes.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.location_modes.id IS 'Primary key.';

--
-- Name: COLUMN location_modes.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.location_modes.code IS 'Stable unique machine-readable code.';

--
-- Name: COLUMN location_modes.label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.location_modes.label IS 'Human-readable label.';

--
-- Name: COLUMN location_modes.sort_order; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.location_modes.sort_order IS 'Display order; lower numbers appear first.';

--
-- Name: COLUMN location_modes.is_active; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.location_modes.is_active IS 'Inactive values stay stored but are hidden from public filters.';

--
-- Name: opportunities; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.opportunities (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    slug text NOT NULL,
    title text NOT NULL,
    category_id uuid NOT NULL,
    status_id uuid NOT NULL,
    official_url text NOT NULL,
    created_by text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    women_only boolean DEFAULT false NOT NULL,
    is_rolling boolean DEFAULT false NOT NULL,
    is_verified boolean DEFAULT false NOT NULL,
    summary text,
    description text,
    offered_by text,
    offered_by_details text,
    min_age integer,
    max_age integer,
    min_class integer,
    max_class integer,
    education_levels text,
    fields_of_study text,
    eligibility_basis_id uuid,
    eligibility_notes text,
    location_mode_id uuid,
    city text,
    country text,
    funding_type_id uuid,
    funding_amount text,
    funding_notes text,
    application_opens date,
    application_deadline date,
    program_start date,
    program_end date,
    timeline_notes text,
    application_url text,
    image_url text,
    image_alt text,
    tags text,
    updated_by text,
    last_verified_at timestamp with time zone,
    deleted_at timestamp with time zone,
    search_vector tsvector GENERATED ALWAYS AS ((((((((((((setweight(to_tsvector('english'::regconfig, COALESCE(title, ''::text)), 'A'::"char") || setweight(to_tsvector('english'::regconfig, COALESCE(summary, ''::text)), 'B'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(description, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(offered_by, ''::text)), 'B'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(education_levels, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(fields_of_study, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(eligibility_notes, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(funding_amount, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(funding_notes, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(city, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(country, ''::text)), 'C'::"char")) || setweight(to_tsvector('english'::regconfig, COALESCE(tags, ''::text)), 'B'::"char"))) STORED,
    embedding public.vector(1536),
    official_url_normalized text GENERATED ALWAYS AS (public.normalize_opportunity_url(official_url)) STORED
);

--
-- Name: TABLE opportunities; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.opportunities IS 'One row per learning opportunity. Soft-deleted with deleted_at.';

--
-- Name: COLUMN opportunities.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.id IS 'Primary key.';

--
-- Name: COLUMN opportunities.slug; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.slug IS 'Unique URL slug used by the public site.';

--
-- Name: COLUMN opportunities.title; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.title IS 'Public title.';

--
-- Name: COLUMN opportunities.category_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.category_id IS 'Required category lookup.';

--
-- Name: COLUMN opportunities.status_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.status_id IS 'Required status lookup.';

--
-- Name: COLUMN opportunities.official_url; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.official_url IS 'Official organiser page.';

--
-- Name: COLUMN opportunities.created_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.created_by IS 'Admin identifier that created the row.';

--
-- Name: COLUMN opportunities.created_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.created_at IS 'Creation timestamp.';

--
-- Name: COLUMN opportunities.updated_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.updated_at IS 'Last update timestamp.';

--
-- Name: COLUMN opportunities.women_only; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.women_only IS 'True when limited to women or girls.';

--
-- Name: COLUMN opportunities.is_rolling; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.is_rolling IS 'True when applications are accepted on a rolling basis.';

--
-- Name: COLUMN opportunities.is_verified; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.is_verified IS 'True when an editor checked the listing against an official source.';

--
-- Name: COLUMN opportunities.summary; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.summary IS 'Short catalogue summary.';

--
-- Name: COLUMN opportunities.description; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.description IS 'Longer description.';

--
-- Name: COLUMN opportunities.offered_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.offered_by IS 'Organiser name.';

--
-- Name: COLUMN opportunities.offered_by_details; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.offered_by_details IS 'Extra organiser details.';

--
-- Name: COLUMN opportunities.min_age; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.min_age IS 'Minimum age in years, if stated.';

--
-- Name: COLUMN opportunities.max_age; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.max_age IS 'Maximum age in years, if stated.';

--
-- Name: COLUMN opportunities.min_class; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.min_class IS 'Minimum Indian school class, if stated.';

--
-- Name: COLUMN opportunities.max_class; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.max_class IS 'Maximum Indian school class, if stated.';

--
-- Name: COLUMN opportunities.education_levels; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.education_levels IS 'Free-text education levels.';

--
-- Name: COLUMN opportunities.fields_of_study; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.fields_of_study IS 'Free-text fields of study.';

--
-- Name: COLUMN opportunities.eligibility_basis_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.eligibility_basis_id IS 'Optional eligibility basis lookup.';

--
-- Name: COLUMN opportunities.eligibility_notes; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.eligibility_notes IS 'Eligibility wording from the official source.';

--
-- Name: COLUMN opportunities.location_mode_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.location_mode_id IS 'Optional location mode lookup.';

--
-- Name: COLUMN opportunities.city; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.city IS 'Primary city, if known.';

--
-- Name: COLUMN opportunities.country; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.country IS 'Primary country, if known.';

--
-- Name: COLUMN opportunities.funding_type_id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.funding_type_id IS 'Optional funding type lookup.';

--
-- Name: COLUMN opportunities.funding_amount; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.funding_amount IS 'Free-text amount, including currency, when confirmed.';

--
-- Name: COLUMN opportunities.funding_notes; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.funding_notes IS 'Funding wording from the official source.';

--
-- Name: COLUMN opportunities.application_opens; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.application_opens IS 'Date applications open, if confirmed.';

--
-- Name: COLUMN opportunities.application_deadline; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.application_deadline IS 'Last date to apply. Null means check the official site.';

--
-- Name: COLUMN opportunities.program_start; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.program_start IS 'Programme start date, if confirmed.';

--
-- Name: COLUMN opportunities.program_end; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.program_end IS 'Programme end date, if confirmed.';

--
-- Name: COLUMN opportunities.timeline_notes; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.timeline_notes IS 'Deadline or cycle notes.';

--
-- Name: COLUMN opportunities.application_url; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.application_url IS 'Direct application URL when it differs from the official page.';

--
-- Name: COLUMN opportunities.image_url; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.image_url IS 'Banner image URL.';

--
-- Name: COLUMN opportunities.image_alt; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.image_alt IS 'Alt text for the banner image.';

--
-- Name: COLUMN opportunities.tags; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.tags IS 'Free-text tags for search.';

--
-- Name: COLUMN opportunities.updated_by; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.updated_by IS 'Admin identifier that last updated the row.';

--
-- Name: COLUMN opportunities.last_verified_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.last_verified_at IS 'When the listing was last checked against an official source.';

--
-- Name: COLUMN opportunities.deleted_at; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.deleted_at IS 'Soft-delete timestamp. Public reads omit deleted rows.';

--
-- Name: COLUMN opportunities.search_vector; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.search_vector IS 'Generated full-text search vector.';

--
-- Name: COLUMN opportunities.embedding; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.embedding IS 'Nullable pgvector embedding filled after save.';

--
-- Name: COLUMN opportunities.official_url_normalized; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.opportunities.official_url_normalized IS 'Official URL normalised for duplicate checks: lowercase host, no scheme, www, trailing slash, query, or fragment.';

--
-- Name: rate_limits; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.rate_limits (
    bucket text NOT NULL,
    client_key text NOT NULL,
    window_start timestamp with time zone NOT NULL,
    hit_count integer NOT NULL,
    CONSTRAINT rate_limits_hit_count_check CHECK ((hit_count > 0))
);

--
-- Name: TABLE rate_limits; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.rate_limits IS 'Shared request counters for public search, the admin agent, and MCP.';

--
-- Name: COLUMN rate_limits.bucket; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.rate_limits.bucket IS 'Route group being limited, such as /api/v1/opportunities/search.';

--
-- Name: COLUMN rate_limits.client_key; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.rate_limits.client_key IS 'SHA-256 of the client address. Raw IP addresses are not stored.';

--
-- Name: COLUMN rate_limits.window_start; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.rate_limits.window_start IS 'Start of the fixed window this counter belongs to.';

--
-- Name: COLUMN rate_limits.hit_count; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.rate_limits.hit_count IS 'Requests counted for this client in the window.';

--
-- Name: statuses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE IF NOT EXISTS public.statuses (
    id uuid DEFAULT gen_random_uuid() NOT NULL,
    code text NOT NULL,
    label text NOT NULL,
    sort_order integer DEFAULT 0 NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

--
-- Name: TABLE statuses; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON TABLE public.statuses IS 'Lookup of lifecycle statuses: draft, published, closed, archived.';

--
-- Name: COLUMN statuses.id; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.statuses.id IS 'Primary key.';

--
-- Name: COLUMN statuses.code; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.statuses.code IS 'Stable unique machine-readable code.';

--
-- Name: COLUMN statuses.label; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.statuses.label IS 'Human-readable label.';

--
-- Name: COLUMN statuses.sort_order; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.statuses.sort_order IS 'Display order; lower numbers appear first.';

--
-- Name: COLUMN statuses.is_active; Type: COMMENT; Schema: public; Owner: -
--

COMMENT ON COLUMN public.statuses.is_active IS 'Inactive values stay stored but are hidden from public filters.';

--
-- Name: categories categories_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'categories_pkey') THEN
    ALTER TABLE ONLY public.categories
        ADD CONSTRAINT categories_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: eligibility_bases eligibility_bases_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'eligibility_bases_pkey') THEN
    ALTER TABLE ONLY public.eligibility_bases
        ADD CONSTRAINT eligibility_bases_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: funding_types funding_types_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'funding_types_pkey') THEN
    ALTER TABLE ONLY public.funding_types
        ADD CONSTRAINT funding_types_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: location_modes location_modes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'location_modes_pkey') THEN
    ALTER TABLE ONLY public.location_modes
        ADD CONSTRAINT location_modes_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: opportunities opportunities_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_pkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: rate_limits rate_limits_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'rate_limits_pkey') THEN
    ALTER TABLE ONLY public.rate_limits
        ADD CONSTRAINT rate_limits_pkey PRIMARY KEY (bucket, client_key, window_start);
    END IF;
END $$;

--
-- Name: statuses statuses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'statuses_pkey') THEN
    ALTER TABLE ONLY public.statuses
        ADD CONSTRAINT statuses_pkey PRIMARY KEY (id);
    END IF;
END $$;

--
-- Name: categories uq_categories_code; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_categories_code') THEN
    ALTER TABLE ONLY public.categories
        ADD CONSTRAINT uq_categories_code UNIQUE (code);
    END IF;
END $$;

--
-- Name: eligibility_bases uq_eligibility_bases_code; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_eligibility_bases_code') THEN
    ALTER TABLE ONLY public.eligibility_bases
        ADD CONSTRAINT uq_eligibility_bases_code UNIQUE (code);
    END IF;
END $$;

--
-- Name: funding_types uq_funding_types_code; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_funding_types_code') THEN
    ALTER TABLE ONLY public.funding_types
        ADD CONSTRAINT uq_funding_types_code UNIQUE (code);
    END IF;
END $$;

--
-- Name: location_modes uq_location_modes_code; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_location_modes_code') THEN
    ALTER TABLE ONLY public.location_modes
        ADD CONSTRAINT uq_location_modes_code UNIQUE (code);
    END IF;
END $$;

--
-- Name: opportunities uq_opportunities_slug; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_opportunities_slug') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT uq_opportunities_slug UNIQUE (slug);
    END IF;
END $$;

--
-- Name: statuses uq_statuses_code; Type: CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'uq_statuses_code') THEN
    ALTER TABLE ONLY public.statuses
        ADD CONSTRAINT uq_statuses_code UNIQUE (code);
    END IF;
END $$;

--
-- Name: ix_opportunities_category_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_category_id ON public.opportunities USING btree (category_id);

--
-- Name: ix_opportunities_deadline; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_deadline ON public.opportunities USING btree (application_deadline);

--
-- Name: ix_opportunities_embedding; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_embedding ON public.opportunities USING hnsw (embedding public.vector_cosine_ops);

--
-- Name: ix_opportunities_official_url_normalized; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_official_url_normalized ON public.opportunities USING btree (official_url_normalized);

--
-- Name: ix_opportunities_public_deadline; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_public_deadline ON public.opportunities USING btree (status_id, application_deadline) WHERE (deleted_at IS NULL);

--
-- Name: ix_opportunities_search_vector; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_search_vector ON public.opportunities USING gin (search_vector);

--
-- Name: ix_opportunities_status_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_opportunities_status_id ON public.opportunities USING btree (status_id);

--
-- Name: ix_rate_limits_window_start; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX IF NOT EXISTS ix_rate_limits_window_start ON public.rate_limits USING btree (window_start);

--
-- Name: uq_opportunities_official_url_normalized; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX IF NOT EXISTS uq_opportunities_official_url_normalized ON public.opportunities USING btree (official_url_normalized) WHERE ((official_url_normalized IS NOT NULL) AND (official_url_normalized <> 'scholarships.gov.in'::text));

--
-- Name: opportunities opportunities_category_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_category_id_fkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_category_id_fkey FOREIGN KEY (category_id) REFERENCES public.categories(id);
    END IF;
END $$;

--
-- Name: opportunities opportunities_eligibility_basis_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_eligibility_basis_id_fkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_eligibility_basis_id_fkey FOREIGN KEY (eligibility_basis_id) REFERENCES public.eligibility_bases(id);
    END IF;
END $$;

--
-- Name: opportunities opportunities_funding_type_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_funding_type_id_fkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_funding_type_id_fkey FOREIGN KEY (funding_type_id) REFERENCES public.funding_types(id);
    END IF;
END $$;

--
-- Name: opportunities opportunities_location_mode_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_location_mode_id_fkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_location_mode_id_fkey FOREIGN KEY (location_mode_id) REFERENCES public.location_modes(id);
    END IF;
END $$;

--
-- Name: opportunities opportunities_status_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'opportunities_status_id_fkey') THEN
    ALTER TABLE ONLY public.opportunities
        ADD CONSTRAINT opportunities_status_id_fkey FOREIGN KEY (status_id) REFERENCES public.statuses(id);
    END IF;
END $$;

--
-- PostgreSQL database dump complete
--
