"""Store a normalised official URL and uniquely index it when the catalogue is clean.

Revision ID: 005_duplicate_official_url
Revises: 004_rate_limits
Create Date: 2026-12-30
"""

from typing import Sequence, Union

from alembic import op

revision: str = "005_duplicate_official_url"
down_revision: Union[str, Sequence[str], None] = "004_rate_limits"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION normalize_opportunity_url(url text)
        RETURNS text
        LANGUAGE plpgsql
        IMMUTABLE
        AS $$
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
        $$;
        """
    )
    op.execute(
        """
        ALTER TABLE opportunities
        ADD COLUMN IF NOT EXISTS official_url_normalized text
        GENERATED ALWAYS AS (normalize_opportunity_url(official_url)) STORED
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_opportunities_official_url_normalized
        ON opportunities (official_url_normalized)
        """
    )
    op.execute(
        """
        COMMENT ON COLUMN opportunities.official_url_normalized IS
        'Official URL normalised for duplicate checks: lowercase host, no scheme, www, trailing slash, query, or fragment.'
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM opportunities)
               AND NOT EXISTS (
                SELECT 1
                FROM opportunities
                WHERE official_url_normalized IS NOT NULL
                GROUP BY official_url_normalized
                HAVING count(*) > 1
            ) THEN
                CREATE UNIQUE INDEX IF NOT EXISTS uq_opportunities_official_url_normalized
                ON opportunities (official_url_normalized)
                WHERE official_url_normalized IS NOT NULL;
            ELSE
                RAISE NOTICE 'Skipping unique official URL index because normalised collisions already exist.';
            END IF;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_opportunities_official_url_normalized")
    op.execute("DROP INDEX IF EXISTS ix_opportunities_official_url_normalized")
    op.execute("ALTER TABLE opportunities DROP COLUMN IF EXISTS official_url_normalized")
    op.execute("DROP FUNCTION IF EXISTS normalize_opportunity_url(text)")
