from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from langchain.tools import tool


@tool
def get_datetime(timezone: str = "UTC") -> str:
    """Get the current date and time for an IANA timezone,
    such as Asia/Kolkata or America/New_York.
    """
    try:
        return datetime.now(ZoneInfo(timezone)).isoformat()
    except (ZoneInfoNotFoundError, ValueError):
        return "Invalid timezone. Use a valid IANA timezone."