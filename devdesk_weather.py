"""devdesk weather service.

Author: Park Jones
What: Turns a US zip code into a place and a current forecast. Zippopotam.us
provides the coordinates, then Open-Meteo provides temperature, conditions,
daily high and low, and wind speed.
How: Call ``fetch_weather`` from the controller with the zip code from the
settings. Failures raise ``ApiError`` with text suitable for the weather card.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from devdesk_api import ApiError, get_json
from devdesk_config import DEFAULT_HTTP_TIMEOUT_SECONDS

ZIP_API_URL = "https://api.zippopotam.us/us"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather interpretation codes used by Open-Meteo.
WEATHER_CODE_DESCRIPTIONS: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


@dataclass(frozen=True, slots=True)
class Location:
    """A place resolved from a zip code."""

    zip_code: str
    place_name: str
    state: str
    latitude: float
    longitude: float


@dataclass(frozen=True, slots=True)
class WeatherSnapshot:
    """One reading for the weather card."""

    zip_code: str
    place_name: str
    state: str
    latitude: float
    longitude: float
    temperature_f: float
    condition: str
    high_f: float
    low_f: float
    wind_mph: float
    source: str
    fetched_at: datetime


def geocode_zip(
    zip_code: str,
    *,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> Location:
    """Resolve a five digit US zip code to a place and coordinates."""
    normalized_zip = zip_code.strip()
    if len(normalized_zip) != 5 or not normalized_zip.isdigit():
        raise ApiError("Enter a five digit US zip code.")

    try:
        data = get_json(
            f"{ZIP_API_URL}/{normalized_zip}",
            timeout=timeout,
            session=session,
        )
    except ApiError as error:
        if error.status_code == 404:
            raise ApiError(
                f"Zip code {normalized_zip} was not found.",
                status_code=404,
            ) from error
        raise ApiError(
            f"Could not look up zip code {normalized_zip}: {error}",
            status_code=error.status_code,
        ) from error

    places = data.get("places")
    if not isinstance(places, list) or not places or not isinstance(places[0], dict):
        raise ApiError(f"Zip code {normalized_zip} has no location data.")

    place = places[0]
    try:
        latitude = float(place["latitude"])
        longitude = float(place["longitude"])
    except (KeyError, TypeError, ValueError) as error:
        raise ApiError("The zip code API returned invalid coordinates.") from error

    return Location(
        zip_code=normalized_zip,
        place_name=str(place.get("place name") or "Unknown place"),
        state=str(place.get("state abbreviation") or place.get("state") or ""),
        latitude=latitude,
        longitude=longitude,
    )


def fetch_weather(
    zip_code: str,
    *,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> WeatherSnapshot:
    """Return the current weather for a zip code."""
    location = geocode_zip(zip_code, timeout=timeout, session=session)
    params = {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto",
        "forecast_days": 1,
    }

    try:
        data = get_json(
            WEATHER_API_URL,
            params=params,
            timeout=timeout,
            session=session,
        )
    except ApiError as error:
        raise ApiError(
            f"Could not load the forecast: {error}",
            status_code=error.status_code,
        ) from error

    current = data.get("current")
    daily = data.get("daily")
    if not isinstance(current, dict) or not isinstance(daily, dict):
        raise ApiError("The forecast API returned an unexpected payload.")

    try:
        temperature_f = float(current["temperature_2m"])
        weather_code = int(current["weather_code"])
        wind_mph = float(current["wind_speed_10m"])
        high_f = float(daily["temperature_2m_max"][0])
        low_f = float(daily["temperature_2m_min"][0])
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ApiError("The forecast API returned incomplete data.") from error

    return WeatherSnapshot(
        zip_code=location.zip_code,
        place_name=location.place_name,
        state=location.state,
        latitude=location.latitude,
        longitude=location.longitude,
        temperature_f=temperature_f,
        condition=describe_weather_code(weather_code),
        high_f=high_f,
        low_f=low_f,
        wind_mph=wind_mph,
        source="open-meteo.com",
        fetched_at=datetime.now(timezone.utc),
    )


def describe_weather_code(weather_code: int) -> str:
    """Map a WMO code to a short condition label."""
    return WEATHER_CODE_DESCRIPTIONS.get(
        weather_code,
        f"Unknown conditions (code {weather_code})",
    )
