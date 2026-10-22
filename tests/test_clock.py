"""Tests for the time and date service.

Author: Park Jones
What: Verifies timeapi.io parsing and the local clock fallback when the API
is unavailable or returns bad data.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Callable

from devdesk_clock import DEFAULT_TIME_ZONE, fetch_time_date
from tests.conftest import FakeResponse, FakeSession

TIME_PAYLOAD = {
    "year": 2026,
    "month": 10,
    "day": 21,
    "hour": 22,
    "minute": 4,
    "seconds": 34,
    "dateTime": "2026-10-21T22:04:34.7217752",
    "date": "10/21/2026",
    "time": "22:04",
    "timeZone": "America/New_York",
    "dayOfWeek": "Wednesday",
    "dstActive": True,
}


def test_parses_api_time(fake_session: Callable[..., FakeSession]) -> None:
    session = fake_session(FakeResponse(TIME_PAYLOAD))
    snapshot = fetch_time_date(session=session)

    assert snapshot.time_text == "22:04:34"
    assert snapshot.date_text == "Wednesday, October 21, 2026"
    assert snapshot.time_zone == "America/New_York"
    assert snapshot.source == "timeapi.io"
    method, url, kwargs = session.requests[0]
    assert method == "GET"
    assert url.endswith("/api/Time/current/zone")
    assert kwargs["params"] == {"timeZone": DEFAULT_TIME_ZONE}


def test_falls_back_to_local_clock_on_http_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({}, status_code=500))
    snapshot = fetch_time_date(session=session)

    assert snapshot.source == "local"
    assert len(snapshot.time_text) == 8
    assert snapshot.date_text


def test_falls_back_to_local_clock_on_bad_payload(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"year": 2026, "month": 10}))
    snapshot = fetch_time_date(session=session)
    assert snapshot.source == "local"


def test_falls_back_to_local_clock_on_invalid_date(
    fake_session: Callable[..., FakeSession],
) -> None:
    payload = dict(TIME_PAYLOAD)
    payload["month"] = 13
    session = fake_session(FakeResponse(payload))
    snapshot = fetch_time_date(session=session)
    assert snapshot.source == "local"
