"""Tests for the zip code and weather service.

Author: Park Jones
What: Verifies zip validation, geocoding, Open-Meteo parsing, friendly 404
handling, malformed payload handling, and weather code descriptions.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Callable

import pytest

from devdesk_api import ApiError
from devdesk_weather import (
    describe_weather_code,
    fetch_weather,
    geocode_zip,
)
from tests.conftest import FakeResponse, FakeSession

ZIP_PAYLOAD = {
    "country": "United States",
    "post code": "90210",
    "places": [
        {
            "place name": "Beverly Hills",
            "longitude": "-118.4065",
            "latitude": "34.0901",
            "state": "California",
            "state abbreviation": "CA",
        }
    ],
}

FORECAST_PAYLOAD = {
    "current": {
        "temperature_2m": 62.8,
        "weather_code": 61,
        "wind_speed_10m": 4.8,
    },
    "daily": {
        "temperature_2m_max": [72.4],
        "temperature_2m_min": [60.7],
    },
}


def test_geocode_parses_place(fake_session: Callable[..., FakeSession]) -> None:
    session = fake_session(FakeResponse(ZIP_PAYLOAD))
    location = geocode_zip("90210", session=session)

    assert location.place_name == "Beverly Hills"
    assert location.state == "CA"
    assert location.latitude == pytest.approx(34.0901)
    assert location.longitude == pytest.approx(-118.4065)
    assert session.requests[0][1].endswith("/us/90210")


def test_fetch_weather_parses_forecast(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(
        FakeResponse(ZIP_PAYLOAD),
        FakeResponse(FORECAST_PAYLOAD),
    )
    weather = fetch_weather("90210", session=session)

    assert weather.place_name == "Beverly Hills"
    assert weather.temperature_f == pytest.approx(62.8)
    assert weather.condition == "Slight rain"
    assert weather.high_f == pytest.approx(72.4)
    assert weather.low_f == pytest.approx(60.7)
    assert weather.wind_mph == pytest.approx(4.8)
    assert weather.source == "open-meteo.com"
    assert session.requests[1][2]["params"]["temperature_unit"] == "fahrenheit"


def test_invalid_zip_never_calls_api(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session()
    with pytest.raises(ApiError) as caught:
        fetch_weather("abc", session=session)
    assert "five digit" in str(caught.value)
    assert session.requests == []


def test_unknown_zip_has_friendly_message(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({}, status_code=404))
    with pytest.raises(ApiError) as caught:
        fetch_weather("00000", session=session)
    assert "was not found" in str(caught.value)
    assert caught.value.status_code == 404


def test_incomplete_forecast_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    incomplete = {"current": {}, "daily": {}}
    session = fake_session(FakeResponse(ZIP_PAYLOAD), FakeResponse(incomplete))
    with pytest.raises(ApiError) as caught:
        fetch_weather("90210", session=session)
    assert "incomplete" in str(caught.value)


def test_weather_code_descriptions() -> None:
    assert describe_weather_code(0) == "Clear sky"
    assert describe_weather_code(95) == "Thunderstorm"
    assert "Unknown" in describe_weather_code(123)
