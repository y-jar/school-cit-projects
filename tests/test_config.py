"""Tests for settings persistence and AI environment overrides.

Author: Park Jones
What: Verifies defaults, normalization, atomic save and reload, corrupt file
handling, and AI configuration from environment values.
How: Run this file with pytest from the repository root.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

import json
from pathlib import Path

from devdesk_config import (
    DEFAULT_AI_BASE_URL,
    DEFAULT_AI_MODEL,
    DEFAULT_NETWORK_REFRESH_MINUTES,
    DEFAULT_ZIP_CODE,
    Settings,
    ai_config_from_env,
    default_settings,
    load_settings,
    save_settings,
)


def test_defaults_are_stable() -> None:
    settings = default_settings()
    assert settings.zip_code == DEFAULT_ZIP_CODE
    assert settings.weather_refresh_minutes == 10
    assert settings.quote_refresh_minutes == 60
    assert settings.network_refresh_minutes == DEFAULT_NETWORK_REFRESH_MINUTES
    assert settings.http_timeout_seconds == 10


def test_normalized_rejects_bad_values() -> None:
    settings = Settings(
        zip_code="abc",
        weather_refresh_minutes=0,
        quote_refresh_minutes=99999,
        network_refresh_minutes=True,
        http_timeout_seconds=0,
    ).normalized()

    assert settings.zip_code == DEFAULT_ZIP_CODE
    assert settings.weather_refresh_minutes == 1
    assert settings.quote_refresh_minutes == 1440
    assert settings.network_refresh_minutes == DEFAULT_NETWORK_REFRESH_MINUTES
    assert settings.http_timeout_seconds == 1


def test_save_and_load_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "settings.json"
    settings = Settings(zip_code="10001", weather_refresh_minutes=5)
    save_settings(settings, path)

    loaded = load_settings(path)
    assert loaded.warning is None
    assert loaded.settings.zip_code == "10001"
    assert loaded.settings.weather_refresh_minutes == 5


def test_missing_file_returns_defaults(tmp_path: Path) -> None:
    loaded = load_settings(tmp_path / "absent.json")
    assert loaded.warning is None
    assert loaded.settings == default_settings()


def test_invalid_json_returns_defaults_with_warning(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("{not json", encoding="utf-8")

    loaded = load_settings(path)
    assert loaded.settings == default_settings()
    assert loaded.warning is not None
    assert "Could not read settings" in loaded.warning


def test_non_object_json_returns_defaults_with_warning(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text(json.dumps(["wrong"]), encoding="utf-8")

    loaded = load_settings(path)
    assert loaded.settings == default_settings()
    assert loaded.warning is not None
    assert "not a JSON object" in loaded.warning


def test_partial_mapping_falls_back_per_field() -> None:
    settings = Settings.from_mapping({"zip_code": "30301"})
    assert settings.zip_code == "30301"
    assert settings.weather_refresh_minutes == 10
    assert settings.http_timeout_seconds == 10


def test_ai_config_defaults_are_keyless() -> None:
    config = ai_config_from_env({})
    assert config.base_url == DEFAULT_AI_BASE_URL
    assert config.model == DEFAULT_AI_MODEL
    assert config.api_key is None


def test_ai_config_reads_overrides() -> None:
    config = ai_config_from_env(
        {
            "DEVDESK_AI_URL": "https://example.test/v1/chat",
            "DEVDESK_AI_KEY": "secret-key",
            "DEVDESK_AI_MODEL": "custom-model",
        }
    )
    assert config.base_url == "https://example.test/v1/chat"
    assert config.api_key == "secret-key"
    assert config.model == "custom-model"
