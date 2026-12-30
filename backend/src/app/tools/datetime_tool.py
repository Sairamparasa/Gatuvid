from datetime import datetime, timezone

from langchain_core.tools import tool


@tool
def get_datetime() -> dict[str, str]:
    """Return the current UTC date, time, and weekday."""

    now = datetime.now(timezone.utc)

    return {
        "timestamp": now.isoformat(),
        "date": now.date().isoformat(),
        "weekday": now.strftime("%A"),
        "timezone": "UTC",
    }