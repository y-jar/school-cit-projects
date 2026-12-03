"""Tests for tier list media statistics."""

from tierlist.models import MediaItem, PresentationOptions, TierList
from tierlist.services.stats import (
    TierListStats,
    collect_stats,
    describe,
    provider_label,
)


def make_item(**overrides) -> MediaItem:
    fields: dict = {
        "id": "cinemeta:tt1",
        "provider": "cinemeta",
        "title": "Item",
        "year": 2000,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
        "raw": None,
    }
    fields.update(overrides)
    return MediaItem(**fields)


def test_empty_grid_statistics() -> None:
    stats = collect_stats(TierList.create(PresentationOptions(columns=2, rows=2)))
    assert stats.total_cells == 4
    assert stats.filled == 0
    assert stats.empty == 4
    assert stats.with_description == 0
    assert stats.by_provider == {}
    assert stats.year_low is None
    assert stats.year_high is None


def test_counts_providers_and_notes() -> None:
    tier_list = TierList.create(PresentationOptions(columns=4, rows=1))
    tier_list.assign(0, make_item(provider="cinemeta"))
    tier_list.assign(1, make_item(provider="cinemeta", title="Two"))
    tier_list.assign(2, make_item(provider="manual", title="Three", year=None))
    tier_list.cards[0].description = "a note"
    stats = collect_stats(tier_list)
    assert stats.filled == 3
    assert stats.empty == 1
    assert stats.with_description == 1
    assert stats.by_provider == {"Movies": 2, "Manual": 1}


def test_year_span_uses_display_years_with_overrides() -> None:
    tier_list = TierList.create(PresentationOptions(columns=2, rows=1))
    tier_list.assign(0, make_item(year=1999))
    tier_list.assign(1, make_item(title="Old", year=2050))
    tier_list.cards[1].year_override = 1959
    stats = collect_stats(tier_list)
    assert stats.year_low == 1959
    assert stats.year_high == 1999


def test_provider_labels_cover_known_providers() -> None:
    assert provider_label("cinemeta") == "Movies"
    assert provider_label("tvmaze") == "TV"
    assert provider_label("gamelegend") == "Games"
    assert provider_label("internet_archive") == "Archive"
    assert provider_label("musicbrainz") == "Music"
    assert provider_label("manual") == "Manual"
    assert provider_label("mystery_source") == "Mystery Source"


def test_describe_formats_for_display() -> None:
    stats = TierListStats(
        total_cells=25,
        filled=3,
        empty=22,
        with_description=1,
        by_provider={"Movies": 2, "Manual": 1},
        year_low=1959,
        year_high=1999,
    )
    display = describe(stats)
    assert display["filled"] == "3 of 25 cards filled"
    assert display["sources"] == "sources: Movies 2, Manual 1"
    assert display["years"] == "years: 1959 to 1999"
    assert display["notes"] == "1 with notes"


def test_describe_handles_empty_and_single_year() -> None:
    empty = describe(TierListStats())
    assert empty["sources"] == "sources: none yet"
    assert empty["years"] == "years: no years"
    single = describe(TierListStats(year_low=1999, year_high=1999))
    assert single["years"] == "years: 1999"
