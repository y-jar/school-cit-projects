"""devdesk configuration and local settings persistence.

Author: Park Jones
What: Defines the constants, defaults, environment overrides, and JSON
settings load and save behavior used by the rest of devdesk.
How: Import the constants or call ``load_settings`` and ``save_settings``.
The Tkinter entry point calls ``load_settings`` once at startup and
``save_settings`` after a valid zip code change.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping

APP_NAME = "devdesk"
APP_VERSION = "0.2"

SETTINGS_FILENAME = "devdesk_settings.json"
SETTINGS_PATH = Path(__file__).with_name(SETTINGS_FILENAME)

DEFAULT_ZIP_CODE = "90210"
DEFAULT_WEATHER_REFRESH_MINUTES = 10
DEFAULT_QUOTE_REFRESH_MINUTES = 60
DEFAULT_NETWORK_REFRESH_MINUTES = 30
DEFAULT_HTTP_TIMEOUT_SECONDS = 10

MIN_REFRESH_MINUTES = 1
MAX_REFRESH_MINUTES = 1440
MIN_TIMEOUT_SECONDS = 1
MAX_TIMEOUT_SECONDS = 60

DEFAULT_AI_BASE_URL = "https://text.pollinations.ai/openai"
DEFAULT_AI_MODEL = "openai"


@dataclass(frozen=True, slots=True)
class Settings:
    """User-controlled values that survive a restart."""

    zip_code: str = DEFAULT_ZIP_CODE
    weather_refresh_minutes: int = DEFAULT_WEATHER_REFRESH_MINUTES
    quote_refresh_minutes: int = DEFAULT_QUOTE_REFRESH_MINUTES
    network_refresh_minutes: int = DEFAULT_NETWORK_REFRESH_MINUTES
    http_timeout_seconds: int = DEFAULT_HTTP_TIMEOUT_SECONDS

    def normalized(self) -> "Settings":
        """Return a copy with every field forced into its accepted range."""
        return Settings(
            zip_code=_normalize_zip_code(self.zip_code),
            weather_refresh_minutes=_normalize_minutes(
                self.weather_refresh_minutes,
                DEFAULT_WEATHER_REFRESH_MINUTES,
            ),
            quote_refresh_minutes=_normalize_minutes(
                self.quote_refresh_minutes,
                DEFAULT_QUOTE_REFRESH_MINUTES,
            ),
            network_refresh_minutes=_normalize_minutes(
                self.network_refresh_minutes,
                DEFAULT_NETWORK_REFRESH_MINUTES,
            ),
            http_timeout_seconds=_normalize_timeout(self.http_timeout_seconds),
        )

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-ready dictionary."""
        return asdict(self)

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "Settings":
        """Build settings from a mapping, falling back per field."""
        defaults = cls()
        return cls(
            zip_code=_as_text(data.get("zip_code"), defaults.zip_code),
            weather_refresh_minutes=_as_number(
                data.get("weather_refresh_minutes"),
                defaults.weather_refresh_minutes,
            ),
            quote_refresh_minutes=_as_number(
                data.get("quote_refresh_minutes"),
                defaults.quote_refresh_minutes,
            ),
            network_refresh_minutes=_as_number(
                data.get("network_refresh_minutes"),
                defaults.network_refresh_minutes,
            ),
            http_timeout_seconds=_as_number(
                data.get("http_timeout_seconds"),
                defaults.http_timeout_seconds,
            ),
        ).normalized()


@dataclass(frozen=True, slots=True)
class SettingsLoad:
    """Settings plus a warning the view can show when a file was unusable."""

    settings: Settings
    warning: str | None = None


@dataclass(frozen=True, slots=True)
class AiConfig:
    """Connection details for the AI chat endpoint."""

    base_url: str = DEFAULT_AI_BASE_URL
    api_key: str | None = None
    model: str = DEFAULT_AI_MODEL


def default_settings() -> Settings:
    """Return the built-in defaults."""
    return Settings()


def load_settings(path: Path = SETTINGS_PATH) -> SettingsLoad:
    """Load settings from JSON, returning defaults when the file is missing.

    A broken or unreadable file never stops the dashboard. The returned
    warning lets the status strip explain why defaults are in use.
    """
    if not path.exists():
        return SettingsLoad(settings=default_settings())

    try:
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except (OSError, json.JSONDecodeError) as error:
        return SettingsLoad(
            settings=default_settings(),
            warning=f"Could not read settings, using defaults: {error}",
        )

    if not isinstance(data, dict):
        return SettingsLoad(
            settings=default_settings(),
            warning="Settings file was not a JSON object, using defaults.",
        )

    return SettingsLoad(settings=Settings.from_mapping(data))


def save_settings(settings: Settings, path: Path = SETTINGS_PATH) -> None:
    """Write settings atomically so a crash cannot leave a partial file."""
    normalized = settings.normalized()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(normalized.to_dict(), indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)


def ai_config_from_env(environ: Mapping[str, str] | None = None) -> AiConfig:
    """Read AI overrides from the environment, keeping keyless defaults."""
    source = os.environ if environ is None else environ
    base_url = source.get("DEVDESK_AI_URL", DEFAULT_AI_BASE_URL).strip()
    model = source.get("DEVDESK_AI_MODEL", DEFAULT_AI_MODEL).strip()
    api_key = source.get("DEVDESK_AI_KEY", "").strip() or None
    return AiConfig(
        base_url=base_url or DEFAULT_AI_BASE_URL,
        api_key=api_key,
        model=model or DEFAULT_AI_MODEL,
    )


def _normalize_zip_code(value: object) -> str:
    text = str(value).strip() if value is not None else ""
    if len(text) == 5 and text.isdigit():
        return text
    return DEFAULT_ZIP_CODE


def _as_text(value: object, default: str) -> str:
    if isinstance(value, str):
        return value
    return default


def _as_number(value: object, default: int) -> int:
    # bool is an int subclass but is never a meaningful refresh interval.
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _normalize_minutes(value: object, default: int) -> int:
    number = _as_number(value, default)
    return max(MIN_REFRESH_MINUTES, min(MAX_REFRESH_MINUTES, number))


def _normalize_timeout(value: object) -> int:
    number = _as_number(value, DEFAULT_HTTP_TIMEOUT_SECONDS)
    return max(MIN_TIMEOUT_SECONDS, min(MAX_TIMEOUT_SECONDS, number))
