"""User settings: output directory, filename template, presentation font."""

import json
from dataclasses import dataclass
from pathlib import Path

from tierlist.config import SETTINGS_PATH

DEFAULT_TEMPLATE = "tierlist_{date}_{time}"


@dataclass
class Settings:
    """User preferences saved between sessions."""

    output_directory: str = ""
    filename_template: str = DEFAULT_TEMPLATE
    presentation_font: str = ""


def load_settings(path: Path | None = None) -> Settings:
    """Load settings from disk, falling back to defaults for any problem."""
    target = path or SETTINGS_PATH
    if not target.is_file():
        return Settings()
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Settings()
    if not isinstance(payload, dict):
        return Settings()
    return Settings(
        output_directory=str(payload.get("output_directory", "")),
        filename_template=str(payload.get("filename_template", DEFAULT_TEMPLATE)),
        presentation_font=str(payload.get("presentation_font", "")),
    )


def save_settings(settings: Settings, path: Path | None = None) -> None:
    """Write settings to disk as JSON."""
    target = path or SETTINGS_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "output_directory": settings.output_directory,
        "filename_template": settings.filename_template,
        "presentation_font": settings.presentation_font,
    }
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
