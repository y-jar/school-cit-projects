"""Tests for user settings persistence."""

from pathlib import Path

from tierlist.services.settings import DEFAULT_TEMPLATE, Settings, load_settings, save_settings


def test_missing_file_returns_defaults(tmp_path: Path) -> None:
    settings = load_settings(tmp_path / "settings.json")
    assert settings.output_directory == ""
    assert settings.filename_template == DEFAULT_TEMPLATE
    assert settings.presentation_font == ""


def test_roundtrip_preserves_values(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    save_settings(
        Settings(
            output_directory="/tmp/tierlist-exports",
            filename_template="mylist_{date}",
            presentation_font="DejaVu Sans",
        ),
        path,
    )
    loaded = load_settings(path)
    assert loaded.output_directory == "/tmp/tierlist-exports"
    assert loaded.filename_template == "mylist_{date}"
    assert loaded.presentation_font == "DejaVu Sans"


def test_corrupt_file_returns_defaults(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("not json", encoding="utf-8")
    settings = load_settings(path)
    assert settings.filename_template == DEFAULT_TEMPLATE


def test_non_object_payload_returns_defaults(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    settings = load_settings(path)
    assert settings.filename_template == DEFAULT_TEMPLATE


def test_unknown_keys_are_ignored(tmp_path: Path) -> None:
    import json

    path = tmp_path / "settings.json"
    save_settings(Settings(presentation_font="Serif"), path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["future_key"] = True
    path.write_text(json.dumps(payload), encoding="utf-8")
    loaded = load_settings(path)
    assert loaded.presentation_font == "Serif"
    assert loaded.filename_template == DEFAULT_TEMPLATE
