"""Tests for the project data model: cards, options, and the tier list."""

from tierlist.models import (
    MAX_COLUMNS,
    MAX_GAP,
    MAX_ROWS,
    MIN_COLUMNS,
    MIN_GAP,
    MIN_ROWS,
    Card,
    MediaItem,
    PresentationOptions,
    TierList,
)


def make_item(**overrides) -> MediaItem:
    """Build a minimal media item, applying keyword overrides."""
    fields: dict = {
        "id": "cinemeta:123",
        "provider": "cinemeta",
        "title": "Sample Title",
        "year": 2024,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
    }
    fields.update(overrides)
    return MediaItem(**fields)


class TestTierListCreation:
    def test_create_builds_empty_grid(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=3, rows=2))
        assert len(tier_list.cards) == 6
        assert all(card.is_empty() for card in tier_list.cards)
        assert [card.index for card in tier_list.cards] == list(range(6))
        assert tier_list.schema_version == 1

    def test_default_grid_is_five_by_five(self) -> None:
        tier_list = TierList.create()
        assert len(tier_list.cards) == 25
        assert tier_list.options.columns == 5
        assert tier_list.options.rows == 5


class TestPresentationOptions:
    def test_columns_and_rows_clamp_to_maximum(self) -> None:
        options = PresentationOptions(columns=99, rows=99)
        assert options.columns == MAX_COLUMNS
        assert options.rows == MAX_ROWS

    def test_columns_and_rows_clamp_to_minimum(self) -> None:
        options = PresentationOptions(columns=0, rows=-3)
        assert options.columns == MIN_COLUMNS
        assert options.rows == MIN_ROWS

    def test_gap_clamps_to_bounds(self) -> None:
        assert PresentationOptions(gap=-5).gap == MIN_GAP
        assert PresentationOptions(gap=500).gap == MAX_GAP


class TestCardDisplay:
    def test_title_override_wins_over_metadata(self) -> None:
        card = Card(index=0, item=make_item(), title_override="My Title")
        assert card.display_title == "My Title"

    def test_blank_title_override_falls_back_to_metadata(self) -> None:
        card = Card(index=0, item=make_item(), title_override="")
        assert card.display_title == "Sample Title"

    def test_title_falls_back_to_placeholder_without_media(self) -> None:
        card = Card(index=0, item=None)
        assert card.display_title == "Untitled"

    def test_year_override_wins_over_metadata(self) -> None:
        card = Card(index=0, item=make_item(year=2024), year_override=1999)
        assert card.display_year == 1999

    def test_year_falls_back_to_metadata(self) -> None:
        card = Card(index=0, item=make_item(year=2024))
        assert card.display_year == 2024

    def test_year_is_none_when_missing(self) -> None:
        card = Card(index=0, item=make_item(year=None))
        assert card.display_year is None

    def test_year_is_none_without_media(self) -> None:
        card = Card(index=0, item=None)
        assert card.display_year is None


class TestCardMutations:
    def test_clear_removes_media_notes_and_overrides(self) -> None:
        card = Card(
            index=0,
            item=make_item(),
            description="note",
            title_override="T",
            year_override=2000,
        )
        card.clear()
        assert card.is_empty()
        assert card.description == ""
        assert card.title_override is None
        assert card.year_override is None


class TestTierListMutations:
    def test_assign_places_item_and_resets_notes(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign(0, make_item())
        tier_list.cards[0].description = "old note"
        tier_list.assign(0, make_item(title="Second"))
        card = tier_list.card_at(0)
        assert card is not None
        assert card.item is not None
        assert card.item.title == "Second"
        assert card.description == ""
        assert card.title_override is None
        assert card.year_override is None

    def test_assign_ignores_out_of_range_index(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign(7, make_item())
        assert tier_list.card_at(0) is not None
        assert tier_list.card_at(0).is_empty()

    def test_clear_empties_the_card(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign(0, make_item())
        tier_list.cards[0].description = "note"
        tier_list.clear(0)
        card = tier_list.card_at(0)
        assert card is not None
        assert card.is_empty()
        assert card.description == ""

    def test_assign_content_preserves_notes_and_overrides(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign_content(0, make_item(), "my note", "Renamed", 2001)
        card = tier_list.card_at(0)
        assert card is not None and card.item is not None
        assert card.description == "my note"
        assert card.title_override == "Renamed"
        assert card.year_override == 2001
        assert card.display_title == "Renamed"
        assert card.display_year == 2001

    def test_assign_content_ignores_out_of_range_index(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign_content(9, make_item(), "note")
        assert tier_list.card_at(0) is not None
        assert tier_list.card_at(0).is_empty()

    def test_swap_moves_full_content(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=2, rows=1))
        tier_list.assign(0, make_item(title="Left", year=2000))
        tier_list.assign(1, make_item(title="Right", year=2001))
        tier_list.cards[0].description = "left note"
        tier_list.cards[0].title_override = "Left Override"
        tier_list.swap(0, 1)
        left = tier_list.card_at(0)
        right = tier_list.card_at(1)
        assert left is not None and right is not None
        assert left.item is not None and right.item is not None
        assert left.item.title == "Right"
        assert left.description == ""
        assert left.title_override is None
        assert right.item.title == "Left"
        assert right.description == "left note"
        assert right.title_override == "Left Override"

    def test_move_transfers_content_and_clears_source(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=2, rows=1))
        tier_list.assign(0, make_item(title="Moved", year=1999))
        tier_list.cards[0].description = "travels with the card"
        tier_list.cards[0].year_override = 2000
        tier_list.move(0, 1)
        source = tier_list.card_at(0)
        target = tier_list.card_at(1)
        assert source is not None and target is not None
        assert source.is_empty()
        assert source.description == ""
        assert target.item is not None
        assert target.item.title == "Moved"
        assert target.description == "travels with the card"
        assert target.year_override == 2000

    def test_move_ignores_filled_target_or_empty_source(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=3, rows=1))
        tier_list.assign(0, make_item(title="A"))
        tier_list.assign(1, make_item(title="B"))
        tier_list.move(0, 1)
        one = tier_list.card_at(1)
        assert one is not None and one.item is not None
        assert one.item.title == "B"
        tier_list.move(2, 0)
        two = tier_list.card_at(0)
        assert two is not None and two.item is not None
        assert two.item.title == "A"

    def test_move_ignores_out_of_range_indexes(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=2, rows=1))
        tier_list.assign(0, make_item())
        tier_list.move(0, 9)
        tier_list.move(-1, 1)
        first = tier_list.card_at(0)
        assert first is not None and first.item is not None
        assert tier_list.card_at(1) is not None
        assert tier_list.card_at(1).is_empty()

    def test_first_empty_index_walks_forward_and_reports_full(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=3, rows=1))
        assert tier_list.first_empty_index() == 0
        tier_list.assign(0, make_item())
        assert tier_list.first_empty_index() == 1
        tier_list.assign(1, make_item())
        tier_list.assign(2, make_item())
        assert tier_list.first_empty_index() is None

    def test_card_at_out_of_range_returns_none(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        assert tier_list.card_at(-1) is None
        assert tier_list.card_at(1) is None


class TestTierListResize:
    def test_grow_appends_empty_cards_and_keeps_content(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=1, rows=1))
        tier_list.assign(0, make_item(title="Keeper"))
        tier_list.resize(2, 2)
        assert len(tier_list.cards) == 4
        first = tier_list.card_at(0)
        assert first is not None
        assert first.item is not None
        assert first.item.title == "Keeper"
        assert all(tier_list.card_at(i).is_empty() for i in range(1, 4))

    def test_shrink_drops_overflow_cards(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=2, rows=2))
        tier_list.resize(1, 2)
        assert len(tier_list.cards) == 2
        assert [card.index for card in tier_list.cards] == [0, 1]

    def test_resize_updates_options_and_reindexes(self) -> None:
        tier_list = TierList.create(PresentationOptions(columns=2, rows=2))
        tier_list.resize(3, 2)
        assert tier_list.options.columns == 3
        assert len(tier_list.cards) == 6
        assert [card.index for card in tier_list.cards] == list(range(6))
