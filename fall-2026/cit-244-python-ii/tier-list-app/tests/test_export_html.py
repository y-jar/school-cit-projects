"""Tests for the HTML export bundle."""

import json
import re
from pathlib import Path

from tierlist.models import MediaItem, PresentationOptions, TierList
from tierlist.services.export import ExportRequest
from tierlist.services.export_html import export_html
from tierlist.services.settings import Settings

FAKE_PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 64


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
        "raw": None,
    }
    fields.update(overrides)
    return MediaItem(**fields)


def make_bundle_request(tmp_path: Path, bundle: Path) -> ExportRequest:
    tier_list = TierList.create(
        PresentationOptions(
            columns=3,
            rows=1,
            title="My Ranked List",
            gap=11,
            show_numbers=True,
        )
    )
    tier_list.assign(0, make_item(image_url="https://example.com/poster.jpg", page_url="https://www.imdb.com/title/tt0133093/"))
    tier_list.cards[0].description = "still unmatched"
    tier_list.cards[0].title_override = "Renamed"
    tier_list.assign(2, make_item(id="manual:pic", provider="manual", title="", media_type="image"))
    local_poster = tmp_path / "poster.png"
    local_poster.write_bytes(FAKE_PNG)
    return ExportRequest(
        tier_list=tier_list,
        settings=Settings(output_directory=str(tmp_path)),
        image_paths={0: str(local_poster), 1: None, 2: None},
        attributions={"cinemeta": "Movie metadata from Cinemeta."},
        output_path=bundle,
    )


def test_bundle_contains_index_cards_data_and_assets(tmp_path: Path) -> None:
    bundle = tmp_path / "exports" / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    assert (bundle / "index.html").is_file()
    assert (bundle / "cards" / "card-0.html").is_file()
    assert (bundle / "cards" / "card-2.html").is_file()
    assert not (bundle / "cards" / "card-1.html").exists()
    assert (bundle / "data.json").is_file()
    assert (bundle / "assets" / "style.css").is_file()
    assert (bundle / "assets" / "particles.js").is_file()
    media = list((bundle / "assets" / "media").glob("*.png"))
    assert len(media) == 1


def test_index_honors_presentation_options(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    index = (bundle / "index.html").read_text(encoding="utf-8")
    assert "My Ranked List" in index
    assert "grid-template-columns: repeat(3, 1fr)" in index
    assert "gap: 11px" in index
    assert "Renamed" in index
    assert '<span class="number">1</span>' in index
    assert "Movie metadata from Cinemeta." in index
    assert "https://example.com/poster.jpg" not in index
    assert 'src="assets/media/' in index


def test_card_page_shows_notes_and_source_link(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    page = (bundle / "cards" / "card-0.html").read_text(encoding="utf-8")
    assert "Renamed" in page
    assert "1999" in page
    assert "still unmatched" in page
    assert "https://www.imdb.com/title/tt0133093/" in page
    assert "Back to My Ranked List" in page


def test_manual_card_without_image_uses_placeholder(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    page = (bundle / "cards" / "card-2.html").read_text(encoding="utf-8")
    assert "placeholder" in page


def test_data_json_maps_images_and_cards(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    payload = json.loads((bundle / "data.json").read_text(encoding="utf-8"))
    assert payload["title"] == "My Ranked List"
    assert len(payload["cards"]) == 3
    assert "https://example.com/poster.jpg" in payload["images"]
    assert payload["images"]["https://example.com/poster.jpg"].startswith(
        "assets/media/"
    )
    assert payload["options"]["gap"] == 11


def test_data_json_sanitizes_manual_image_paths(tmp_path: Path) -> None:
    local = tmp_path / "my photo.png"
    local.write_bytes(FAKE_PNG)
    tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
    tier_list.assign(
        0,
        MediaItem(
            id="manual:x",
            provider="manual",
            title="Mine",
            year=None,
            subtitle=None,
            image_url=str(local),
            page_url=None,
            media_type="image",
            raw=None,
        ),
    )
    bundle = tmp_path / "bundle"
    request = ExportRequest(
        tier_list=tier_list,
        settings=Settings(output_directory=str(tmp_path)),
        image_paths={0: str(local)},
        attributions={},
        output_path=bundle,
    )
    export_html(request)
    payload = json.loads((bundle / "data.json").read_text(encoding="utf-8"))
    assert "my photo.png" in payload["images"]
    assert str(local) not in payload["images"]
    assert str(tmp_path) not in payload["images"]


def test_index_contains_statistics_section(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    index = (bundle / "index.html").read_text(encoding="utf-8")
    assert "Statistics" in index
    assert "2 of 3 cards filled" in index
    assert "sources: Manual 1, Movies 1" in index
    assert "years: 1999" in index
    assert "1 with notes" in index


def test_index_lists_all_card_information(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    index = (bundle / "index.html").read_text(encoding="utf-8")
    assert "All cards" in index
    assert "still unmatched" in index
    assert '<a href="cards/card-0.html">Renamed</a>' in index
    assert 'cards/card-1.html' not in index
    assert "Movies" in index
    assert "Manual" in index


def test_card_page_shows_source_line(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    page = (bundle / "cards" / "card-0.html").read_text(encoding="utf-8")
    assert "Source: Movies" in page


def test_grid_card_shows_clamped_note(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    index = (bundle / "index.html").read_text(encoding="utf-8")
    assert '<span class="note">still unmatched</span>' in index
    assert index.count('class="note"') == 1


def _local_references(html: str) -> list[str]:
    refs = re.findall(r'(?:src|href)="([^"]+)"', html)
    return [
        ref
        for ref in refs
        if not ref.startswith(("http:", "https:", "mailto:", "#"))
    ]


def test_bundle_is_offline_complete(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle"
    export_html(make_bundle_request(tmp_path, bundle))
    pages = list((bundle / "cards").glob("*.html")) + [bundle / "index.html"]
    for page in pages:
        for ref in _local_references(page.read_text(encoding="utf-8")):
            target = (page.parent / ref).resolve()
            assert target.exists(), f"{page.name} references missing {ref}"
