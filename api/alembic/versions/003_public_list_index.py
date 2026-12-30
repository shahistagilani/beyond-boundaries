"""Add a partial index for the public opportunity list.

Revision ID: 003_public_list_index
Revises: 002_schema_comments
Create Date: 2026-12-30
"""

from typing import Sequence, Union

from alembic import op

revision: str = "003_public_list_index"
down_revision: Union[str, Sequence[str], None] = "002_schema_comments"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_opportunities_public_deadline
        ON opportunities (status_id, application_deadline)
        WHERE deleted_at IS NULL
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_opportunities_public_deadline")
