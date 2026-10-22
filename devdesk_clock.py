"""devdesk clock and date service.

Author: Park Jones
What: Fetches the current time and date from timeapi.io and returns a
snapshot for the clock card. If the API fails, the local system clock is
used and the snapshot says so.
How: Call ``fetch_time_date`` from the controller. The view only reads the
returned ``TimeDateSnapshot`` fields.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from devdesk_api import ApiError, get_json
from devdesk_config import DEFAULT_HTTP_TIMEOUT_SECONDS

TIME_API_URL = "https://timeapi.io/api/Time/current/zone"
DEFAULT_TIME_ZONE = "America/New_York"


@dataclass(frozen=True, slots=True)
class TimeDateSnapshot:
    """One reading for the clock card."""

    time_text: str
    date_text: str
    time_zone: str
    source: str
    fetched_at: datetime


def fetch_time_date(
    time_zone: str = DEFAULT_TIME_ZONE,
    *,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> TimeDateSnapshot:
    """Return API time, or a local-clock snapshot if the API is unavailable."""
    try:
        data = get_json(
            TIME_API_URL,
            params={"timeZone": time_zone},
            timeout=timeout,
            session=session,
        )
        return _snapshot_from_payload(data, time_zone)
    except ApiError:
        return _local_snapshot()


def _snapshot_from_payload(
    data: dict[str, object],
    requested_time_zone: str,
) -> TimeDateSnapshot:
    try:
        year = int(data["year"])
        month = int(data["month"])
        day = int(data["day"])
        hour = int(data["hour"])
        minute = int(data["minute"])
        seconds = int(data["seconds"])
    except (KeyError, TypeError, ValueError) as error:
        raise ApiError("The time API returned an unexpected payload.") from error

    # Constructing a datetime validates ranges such as month 13 or hour 25.
    try:
        datetime(year, month, day, hour, minute, seconds)
    except ValueError as error:
        raise ApiError("The time API returned an invalid date or time.") from error

    day_of_week = str(data.get("dayOfWeek") or "")
    time_zone = str(data.get("timeZone") or requested_time_zone)
    date_text = f"{day_of_week}, {calendar.month_name[month]} {day}, {year}"
    return TimeDateSnapshot(
        time_text=f"{hour:02d}:{minute:02d}:{seconds:02d}",
        date_text=date_text,
        time_zone=time_zone,
        source="timeapi.io",
        fetched_at=datetime.now(timezone.utc),
    )


def _local_snapshot() -> TimeDateSnapshot:
    now = datetime.now().astimezone()
    return TimeDateSnapshot(
        time_text=now.strftime("%H:%M:%S"),
        date_text=f"{now.strftime('%A, %B')} {now.day}, {now.year}",
        time_zone=now.tzname() or "local",
        source="local",
        fetched_at=now,
    )
