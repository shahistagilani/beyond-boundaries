"""Point CSSS and PM YASASVI school listings at scheme-specific official pages.

Revision ID: 006_scheme_official_urls
Revises: 005_duplicate_official_url
Create Date: 2026-12-30
"""

from typing import Sequence, Union

from alembic import op

revision: str = "006_scheme_official_urls"
down_revision: Union[str, Sequence[str], None] = "005_duplicate_official_url"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CSSS_URL = "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf"
YASASVI_URL = "https://scholarships.gov.in/public/schemeGuidelines/3061_G.pdf"
PORTAL_URL = "https://scholarships.gov.in/"


def upgrade() -> None:
    op.execute(
        f"""
        UPDATE opportunities
        SET official_url = '{CSSS_URL}',
            updated_at = NOW(),
            last_verified_at = NOW()
        WHERE slug = 'csss'
          AND official_url = '{PORTAL_URL}'
        """
    )
    op.execute(
        f"""
        UPDATE opportunities
        SET official_url = '{YASASVI_URL}',
            updated_at = NOW(),
            last_verified_at = NOW()
        WHERE slug = 'yasasvi-schools'
          AND official_url = '{PORTAL_URL}'
        """
    )


def downgrade() -> None:
    op.execute(
        f"""
        UPDATE opportunities
        SET official_url = '{PORTAL_URL}',
            updated_at = NOW()
        WHERE slug = 'csss'
          AND official_url = '{CSSS_URL}'
        """
    )
    op.execute(
        f"""
        UPDATE opportunities
        SET official_url = '{PORTAL_URL}',
            updated_at = NOW()
        WHERE slug = 'yasasvi-schools'
          AND official_url = '{YASASVI_URL}'
        """
    )
