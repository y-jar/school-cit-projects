"""Offscreen smoke tests for the main window wiring."""

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from tierlist.ui.main_window import MainWindow


@pytest.fixture()
def window(qapp) -> MainWindow:
    """Create and show a fresh main window for one test."""
    main = MainWindow()
    main.show()
    return main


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
    assert window.expanded_index == 0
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
