"""India-local calendar helpers. Opportunity deadlines are compared in Asia/Kolkata."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

INDIA_TZ = ZoneInfo("Asia/Kolkata")


def india_today() -> date:
    """Return today's date in Asia/Kolkata, independent of the server timezone."""
    return datetime.now(INDIA_TZ).date()
