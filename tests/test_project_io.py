"""Tests for project save and load as versioned JSON."""

import json
from pathlib import Path

import pytest

from tierlist.models import MediaItem, PresentationOptions, TierList
from tierlist.services.project_io import ProjectLoadError, load_project, save_project


def make_item(**overrides) -> MediaItem:
    fields: dict = {
        "id": "cinemeta:tt0133093",
        "provider": "cinemeta",
        "title": "The Matrix",
        "year": 1999,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
        "raw": {"source": "fixture"},
    }
    fields.update(overrides)
    return MediaItem(**fields)


def make_saved_project(path: Path) -> None:
    tier_list = TierList.create(PresentationOptions(columns=2, rows=2, gap=12))
    tier_list.assign(0, make_item())
    tier_list.cards[0].description = "note A"
    tier_list.cards[0].title_override = "Renamed"
    tier_list.cards[0].year_override = 2001
    tier_list.assign(3, make_item(id="manual:x", provider="manual", title="Mine", media_type="image"))
    manual = [make_item(id="manual:pic", provider="manual", title="Pic", media_type="image")]
    save_project(path, tier_list, manual)


def test_roundtrip_preserves_everything(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    make_saved_project(path)
    loaded, manual = load_project(path)
    assert loaded.options.columns == 2
    assert loaded.options.gap == 12
    assert loaded.schema_version == 1
    assert len(loaded.cards) == 4
    first = loaded.card_at(0)
    assert first is not None and first.item is not None
    assert first.item.id == "cinemeta:tt0133093"
    assert first.item.raw == {"source": "fixture"}
    assert first.description == "note A"
    assert first.title_override == "Renamed"
    assert first.year_override == 2001
    fourth = loaded.card_at(3)
    assert fourth is not None and fourth.item is not None
    assert fourth.item.provider == "manual"
    assert manual[0].id == "manual:pic"


def test_saved_file_is_versioned_json(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    make_saved_project(path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == 1
    assert isinstance(payload["cards"], list)
    assert isinstance(payload["options"], dict)


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(ProjectLoadError, match="read"):
        load_project(tmp_path / "absent.json")


def test_corrupt_file_raises(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(ProjectLoadError):
        load_project(path)


def test_non_object_raises(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    path.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ProjectLoadError, match="not a tier list"):
        load_project(path)


def test_newer_schema_raises(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    path.write_text(json.dumps({"schema_version": 99}), encoding="utf-8")
    with pytest.raises(ProjectLoadError, match="newer"):
        load_project(path)


def test_unsupported_older_schema_raises(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    path.write_text(json.dumps({"schema_version": 0}), encoding="utf-8")
    with pytest.raises(ProjectLoadError, match="not supported"):
        load_project(path)


def test_card_list_is_normalized_to_options(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    payload = {
        "schema_version": 1,
        "name": "Short",
        "options": {"columns": 2, "rows": 2},
        "cards": [
            {"index": 0, "item": None, "description": "", "title_override": None, "year_override": None}
        ],
        "manual_items": [],
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    loaded, _manual = load_project(path)
    assert len(loaded.cards) == 4
    assert all(card.is_empty() for card in loaded.cards)


def test_malformed_card_entry_raises(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    payload = {"schema_version": 1, "cards": ["nope"]}
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ProjectLoadError, match="malformed"):
        load_project(path)


def test_empty_project_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "project.json"
    save_project(path, TierList.create(), [])
    loaded, manual = load_project(path)
    assert len(loaded.cards) == 25
    assert all(card.is_empty() for card in loaded.cards)
    assert manual == []
