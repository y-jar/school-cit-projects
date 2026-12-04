"""Project persistence: versioned JSON save and load with a migration hook."""

import json
from collections.abc import Callable
from pathlib import Path

from tierlist.models import (
    SCHEMA_VERSION,
    Card,
    MediaItem,
    PresentationOptions,
    TierList,
)


class ProjectLoadError(Exception):
    """Raised when a project file cannot be loaded."""

    def __init__(self, message: str) -> None:
        """Store the user-facing message."""
        super().__init__(message)
        self.message = message


MIGRATIONS: dict[int, Callable[[dict], dict]] = {}


def save_project(path: Path, tier_list: TierList, manual_items: list[MediaItem]) -> None:
    """Write the tier list and manual items as versioned JSON."""
    payload = {
        "schema_version": SCHEMA_VERSION,
        "name": tier_list.name,
        "options": {
            "title": tier_list.options.title,
            "show_titles": tier_list.options.show_titles,
            "columns": tier_list.options.columns,
            "rows": tier_list.options.rows,
            "background_type": tier_list.options.background_type,
            "background_color": tier_list.options.background_color,
            "gap": tier_list.options.gap,
            "show_numbers": tier_list.options.show_numbers,
        },
        "cards": [
            {
                "index": card.index,
                "item": _item_payload(card.item) if card.item else None,
                "description": card.description,
                "title_override": card.title_override,
                "year_override": card.year_override,
            }
            for card in tier_list.cards
        ],
        "manual_items": [_item_payload(item) for item in manual_items],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_project(path: Path) -> tuple[TierList, list[MediaItem]]:
    """Load a project file and return the tier list and manual items."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ProjectLoadError("The file could not be read as a project.") from error
    if not isinstance(payload, dict) or "schema_version" not in payload:
        raise ProjectLoadError("The file is not a tier list project.")
    version = payload.get("schema_version")
    if not isinstance(version, int):
        raise ProjectLoadError("The file has an unreadable schema version.")
    if version > SCHEMA_VERSION:
        raise ProjectLoadError("The file was saved by a newer version of the app.")
    payload = _migrate(payload)
    tier_list = _tier_list_from(payload)
    manual_items = [
        _item_from(entry)
        for entry in payload.get("manual_items", [])
        if isinstance(entry, dict)
    ]
    return tier_list, manual_items


def _migrate(payload: dict) -> dict:
    """Run older payloads through the registered migration steps."""
    version = payload["schema_version"]
    while version < SCHEMA_VERSION:
        step = MIGRATIONS.get(version)
        if step is None:
            raise ProjectLoadError(f"Project schema {version} is not supported.")
        payload = step(payload)
        version = payload["schema_version"] = version + 1
    return payload


def _tier_list_from(payload: dict) -> TierList:
    options = _options_from(payload.get("options", {}))
    entries = payload.get("cards", [])
    if not isinstance(entries, list):
        raise ProjectLoadError("The file has a malformed card list.")
    cards = [
        _card_from(entry, position) for position, entry in enumerate(entries)
    ]
    name = str(payload.get("name", "Untitled"))
    tier_list = TierList(cards=cards, options=options, name=name)
    tier_list.resize(options.columns, options.rows)
    return tier_list


def _options_from(data: object) -> PresentationOptions:
    options = PresentationOptions()
    if not isinstance(data, dict):
        return options
    try:
        options.title = str(data.get("title", options.title))
        options.show_titles = bool(data.get("show_titles", options.show_titles))
        options.columns = int(data.get("columns", options.columns))
        options.rows = int(data.get("rows", options.rows))
        options.background_type = str(
            data.get("background_type", options.background_type)
        )
        options.background_color = str(
            data.get("background_color", options.background_color)
        )
        options.gap = int(data.get("gap", options.gap))
        options.show_numbers = bool(data.get("show_numbers", options.show_numbers))
    except (TypeError, ValueError):
        return PresentationOptions()
    options.clamp()
    return options


def _card_from(entry: object, position: int) -> Card:
    if not isinstance(entry, dict):
        raise ProjectLoadError("The file has a malformed card entry.")
    item_data = entry.get("item")
    item = _item_from(item_data) if item_data is not None else None
    year = entry.get("year_override")
    try:
        year = int(year) if year is not None else None
    except (TypeError, ValueError):
        year = None
    return Card(
        index=position,
        item=item,
        description=str(entry.get("description", "")),
        title_override=entry.get("title_override") or None,
        year_override=year,
    )


def _item_payload(item: MediaItem) -> dict:
    return {
        "id": item.id,
        "provider": item.provider,
        "title": item.title,
        "year": item.year,
        "subtitle": item.subtitle,
        "image_url": item.image_url,
        "page_url": item.page_url,
        "media_type": item.media_type,
        "raw": item.raw,
    }


def _item_from(data: object) -> MediaItem:
    if not isinstance(data, dict):
        raise ProjectLoadError("The file has a malformed media item.")
    year = data.get("year")
    raw = data.get("raw")
    return MediaItem(
        id=str(data.get("id", "")),
        provider=str(data.get("provider", "")),
        title=str(data.get("title", "")),
        year=year if isinstance(year, int) else None,
        subtitle=data.get("subtitle") or None,
        image_url=data.get("image_url") or None,
        page_url=data.get("page_url") or None,
        media_type=str(data.get("media_type", "")),
        raw=raw if isinstance(raw, dict) else None,
    )
