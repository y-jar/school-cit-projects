"""Offscreen smoke tests for the main window wiring."""

from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from tierlist.models import MediaItem
from tierlist.providers.cache import DiskCache
from tierlist.ui.main_window import MainWindow
from fakes import UNAVAILABLE_MESSAGE, FakeSearchService, make_sample_items


@pytest.fixture()
def window(qapp, tmp_path: Path) -> MainWindow:
    service = FakeSearchService(make_sample_items())
    cache = DiskCache(tmp_path / "cache")
    main = MainWindow(service, cache)
    main.show()
    return main


@pytest.fixture()
def blocked_window(qapp, tmp_path: Path) -> MainWindow:
    service = FakeSearchService(
        make_sample_items(), unavailable_categories=frozenset({"movies"})
    )
    cache = DiskCache(tmp_path / "cache")
    main = MainWindow(service, cache)
    main.show()
    return main


def make_manual_item(path: Path) -> MediaItem:
    path.write_bytes(b"\x89PNG-fake")
    return MediaItem(
        id="manual:test",
        provider="manual",
        title="My import",
        year=None,
        subtitle=None,
        image_url=str(path),
        page_url=None,
        media_type="image",
    )


def test_window_builds_empty_grid(window: MainWindow) -> None:
    widgets = window.grid.card_widgets()
    expected = window.tier_list.options.columns * window.tier_list.options.rows
    assert len(widgets) == expected
    assert all(widget.card.is_empty() for widget in widgets)


def test_seed_fills_first_empty_cards(window: MainWindow) -> None:
    window.seed_sample()
    window.seed_sample()
    first = window.tier_list.card_at(0)
    second = window.tier_list.card_at(1)
    assert first is not None and first.item is not None
    assert first.item.title == "The Matrix"
    assert second is not None and second.item is not None
    assert second.item.title == "Hollow Knight"


def test_single_click_toggles_expansion(window: MainWindow) -> None:
    window.seed_sample()
    widget = window.grid.card_widgets()[0]
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)
    QTest.qWait(300)
    assert window.expanded_index == 0
    widget = window.grid.card_widgets()[0]
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)
    QTest.qWait(300)
    assert window.expanded_index is None


def test_only_one_card_expanded_at_a_time(window: MainWindow) -> None:
    window.seed_sample()
    window.seed_sample()
    QTest.mouseClick(window.grid.card_widgets()[0], Qt.MouseButton.LeftButton)
    QTest.qWait(300)
    assert window.expanded_index == 0
    QTest.mouseClick(window.grid.card_widgets()[1], Qt.MouseButton.LeftButton)
    QTest.qWait(300)
    assert window.expanded_index == 1


def test_delete_request_clears_card(window: MainWindow) -> None:
    window.seed_sample()
    window.grid.card_widgets()[0].delete_requested.emit(0)
    card = window.tier_list.card_at(0)
    assert card is not None
    assert card.is_empty()


def test_delete_collapses_expanded_card(window: MainWindow) -> None:
    window.seed_sample()
    QTest.mouseClick(window.grid.card_widgets()[0], Qt.MouseButton.LeftButton)
    QTest.qWait(300)
    window.grid.card_widgets()[0].delete_requested.emit(0)
    assert window.expanded_index is None


def test_set_grid_size_resizes_and_preserves(window: MainWindow) -> None:
    window.seed_sample()
    window.set_grid_size(7, 3)
    assert window.tier_list.options.columns == 7
    assert window.tier_list.options.rows == 3
    assert len(window.grid.card_widgets()) == 21
    first = window.tier_list.card_at(0)
    assert first is not None and first.item is not None


def test_grid_uses_gap_spacing(window: MainWindow) -> None:
    window.tier_list.options.gap = 32
    window.set_grid_size(5, 5)
    layout_spacing = window.grid.card_widgets()[0].parentWidget().layout().spacing()
    assert layout_spacing == 32


def test_search_renders_result_tiles(window: MainWindow) -> None:
    panel = window.sidebar.add_panel
    panel._search_edit.setText("matrix")
    panel.run_search()
    QTest.qWait(300)
    tiles = panel.result_tiles()
    assert len(tiles) == 3
    assert [tile.item.title for tile in tiles] == [
        "Sample Movie",
        "Sample Game",
        "Sample Album",
    ]
    assert panel._status_label.text() == "3 results."


def test_double_click_tile_places_item_on_first_empty_card(window: MainWindow) -> None:
    panel = window.sidebar.add_panel
    panel._search_edit.setText("matrix")
    panel.run_search()
    QTest.qWait(300)
    tiles = panel.result_tiles()
    tiles[0].double_clicked.emit(tiles[0].item)
    card = window.tier_list.card_at(0)
    assert card is not None and card.item is not None
    assert card.item.title == "Sample Movie"


def test_missing_credentials_shows_message(blocked_window: MainWindow) -> None:
    panel = blocked_window.sidebar.add_panel
    panel.select_category("movies")
    message_widget = panel._results_layout.itemAt(0).widget()
    assert message_widget.text() == UNAVAILABLE_MESSAGE


def test_options_title_updates_heading(window: MainWindow) -> None:
    panel = window.sidebar.options_panel
    panel._title_edit.setText("My Ranked List")
    panel._title_edit.setFocus()
    QTest.keyClick(panel._title_edit, Qt.Key.Key_Return)
    assert window.tier_list.options.title == "My Ranked List"
    assert window._heading_label.text() == "My Ranked List"


def test_options_width_spin_resizes_grid(window: MainWindow) -> None:
    panel = window.sidebar.options_panel
    panel._width_spin.setValue(6)
    assert window.tier_list.options.columns == 6
    assert len(window.grid.card_widgets()) == 30


def test_options_show_numbers_flags_cards(window: MainWindow) -> None:
    window.seed_sample()
    panel = window.sidebar.options_panel
    panel._show_numbers_check.setChecked(True)
    first_widget = window.grid.card_widgets()[0]
    assert first_widget._number_label.isVisibleTo(first_widget) is True


def test_imported_item_shows_in_custom_and_places(
    window: MainWindow, tmp_path: Path
) -> None:
    item = make_manual_item(tmp_path / "import.png")
    window._on_imported(item)
    panel = window.sidebar.add_panel
    assert panel.current_category() == "custom"
    assert len(panel.result_tiles()) == 1
    tile = panel.result_tiles()[0]
    tile.double_clicked.emit(tile.item)
    card = window.tier_list.card_at(0)
    assert card is not None and card.item is not None
    assert card.item.id == "manual:test"
