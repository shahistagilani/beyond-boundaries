"""Add a shared rate_limits table for serverless request counters.

Revision ID: 004_rate_limits
Revises: 003_public_list_index
Create Date: 2026-12-30
"""

from typing import Sequence, Union

from alembic import op

revision: str = "004_rate_limits"
down_revision: Union[str, Sequence[str], None] = "003_public_list_index"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS rate_limits (
            bucket text NOT NULL,
            client_key text NOT NULL,
            window_start timestamptz NOT NULL,
            hit_count integer NOT NULL,
            CONSTRAINT rate_limits_pkey PRIMARY KEY (bucket, client_key, window_start),
            CONSTRAINT rate_limits_hit_count_check CHECK (hit_count > 0)
        )
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_rate_limits_window_start
        ON rate_limits (window_start)
        """
    )
    op.execute("COMMENT ON TABLE rate_limits IS 'Shared request counters for public search, the admin agent, and MCP.'")
    op.execute("COMMENT ON COLUMN rate_limits.bucket IS 'Route group being limited, such as /api/v1/opportunities/search.'")
    op.execute("COMMENT ON COLUMN rate_limits.client_key IS 'SHA-256 of the client address. Raw IP addresses are not stored.'")
    op.execute("COMMENT ON COLUMN rate_limits.window_start IS 'Start of the fixed window this counter belongs to.'")
    op.execute("COMMENT ON COLUMN rate_limits.hit_count IS 'Requests counted for this client in the window.'")


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_rate_limits_window_start")
    op.execute("DROP TABLE IF EXISTS rate_limits")
