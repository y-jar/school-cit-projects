"""Offscreen smoke tests for the main window wiring."""

from pathlib import Path

import pytest
from PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QPushButton

from tierlist.models import MediaItem
from tierlist.providers.cache import DiskCache
from tierlist.services.settings import Settings
from tierlist.ui.dialogs.export import ExportDialog
from tierlist.ui.dialogs.settings import SettingsDialog
from tierlist.ui.dragdrop import DragPayload, make_mime_data
from tierlist.ui.main_window import MainWindow
from tierlist.ui.panels.add_items import ResultTile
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


def test_single_click_toggles_expansion_immediately(window: MainWindow) -> None:
    window.seed_sample()
    widget = window.grid.card_widgets()[0]
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)
    assert window.expanded_index == 0
    widget = window.grid.card_widgets()[0]
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)
    assert window.expanded_index is None


def test_only_one_card_expanded_at_a_time(window: MainWindow) -> None:
    window.seed_sample()
    window.seed_sample()
    QTest.mouseClick(window.grid.card_widgets()[0], Qt.MouseButton.LeftButton)
    assert window.expanded_index == 0
    QTest.mouseClick(window.grid.card_widgets()[1], Qt.MouseButton.LeftButton)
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


def test_card_spacing_equals_gap_exactly(window: MainWindow) -> None:
    window.resize(1600, 900)
    for gap in (0, 13):
        window.tier_list.options.gap = gap
        window.set_grid_size(5, 5)
        QTest.qWait(20)
        cards = window.grid.card_widgets()
        horizontal = cards[1].x() - (cards[0].x() + cards[0].width())
        vertical = cards[5].y() - (cards[0].y() + cards[0].height())
        assert horizontal == gap
        assert vertical == gap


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


def test_card_drag_swaps_filled_cards(window: MainWindow) -> None:
    window.seed_sample()
    window.seed_sample()
    window.tier_list.card_at(0).description = "note A"
    window.tier_list.card_at(1).description = "note B"
    window.grid.card_widgets()[0].card_move_requested.emit(0, 1)
    zero = window.tier_list.card_at(0)
    one = window.tier_list.card_at(1)
    assert zero is not None and one is not None
    assert zero.item is not None and one.item is not None
    assert zero.item.title == "Hollow Knight"
    assert zero.description == "note B"
    assert one.item.title == "The Matrix"
    assert one.description == "note A"


def test_card_drag_moves_to_empty_cell(window: MainWindow) -> None:
    window.seed_sample()
    window.tier_list.card_at(0).description = "note A"
    window.grid.card_widgets()[0].card_move_requested.emit(0, 5)
    zero = window.tier_list.card_at(0)
    five = window.tier_list.card_at(5)
    assert zero is not None and zero.is_empty()
    assert five is not None and five.item is not None
    assert five.item.title == "The Matrix"
    assert five.description == "note A"


def test_card_drag_same_cell_is_noop(window: MainWindow) -> None:
    window.seed_sample()
    window.grid.card_widgets()[0].card_move_requested.emit(0, 0)
    first = window.tier_list.card_at(0)
    assert first is not None and first.item is not None
    assert first.item.title == "The Matrix"


def test_card_payload_routing_by_origin(window: MainWindow) -> None:
    widget = window.grid.card_widgets()[0]
    item = make_sample_items()[0]
    received: list[tuple] = []
    widget.item_dropped.connect(lambda index, it: received.append(("drop", index)))
    widget.card_move_requested.connect(
        lambda source, target: received.append(("move", source, target))
    )
    widget._route_payload(DragPayload(item=item))
    widget._route_payload(DragPayload(item=item, source_index=3))
    assert received == [("drop", 0), ("move", 3, 0)]


def test_drop_places_carried_item_on_empty_card(window: MainWindow) -> None:
    item = make_sample_items()[0]
    window._on_carry_started(item)
    window.grid.card_widgets()[0].item_dropped.emit(0, item)
    card = window.tier_list.card_at(0)
    assert card is not None and card.item is not None
    assert card.item.title == "Sample Movie"
    assert window.carried_content is None


def test_drop_on_filled_displaces_content_to_carry(window: MainWindow) -> None:
    items = make_sample_items()
    window.seed_sample()
    first = window.tier_list.card_at(0)
    assert first is not None
    first.description = "note A"
    window._on_carry_started(items[1])
    window.grid.card_widgets()[0].item_dropped.emit(0, items[1])
    card = window.tier_list.card_at(0)
    assert card is not None and card.item is not None
    assert card.item.title == "Sample Game"
    carried = window.carried_content
    assert carried is not None
    assert carried.item.title == "The Matrix"
    assert carried.description == "note A"


def test_displaced_notes_survive_replacement(window: MainWindow) -> None:
    items = make_sample_items()
    window.seed_sample()
    window.tier_list.card_at(0).description = "note A"
    window._on_carry_started(items[1])
    window.grid.card_widgets()[0].item_dropped.emit(0, items[1])
    carried = window.carried_content
    assert carried is not None
    window._on_carry_started(carried.item)
    assert window.carried_content is carried
    assert carried.description == "note A"
    window.grid.card_widgets()[5].item_dropped.emit(5, carried.item)
    replanted = window.tier_list.card_at(5)
    assert replanted is not None and replanted.item is not None
    assert replanted.item.title == "The Matrix"
    assert replanted.description == "note A"
    assert window.carried_content is None


def test_escape_clears_carry(window: MainWindow) -> None:
    item = make_sample_items()[0]
    window._on_carry_started(item)
    assert window.carried_content is not None
    escape_shortcuts = [
        shortcut
        for shortcut in window.findChildren(QShortcut)
        if shortcut.key() == QKeySequence(Qt.Key.Key_Escape)
    ]
    assert len(escape_shortcuts) == 1
    escape_shortcuts[0].activated.emit()
    assert window.carried_content is None


def test_status_bar_and_strip_track_carry(window: MainWindow) -> None:
    item = make_sample_items()[0]
    strip = window.sidebar.add_panel.carry_strip
    window._on_carry_started(item)
    assert "Carrying" in window.statusBar().currentMessage()
    assert strip.isVisibleTo(window.sidebar.add_panel)
    window._on_escape()
    assert window.statusBar().currentMessage() == ""
    assert not strip.isVisibleTo(window.sidebar.add_panel)


def test_card_accepts_only_media_mime(window: MainWindow) -> None:
    widget = window.grid.card_widgets()[0]
    item = make_sample_items()[0]
    assert widget.accepts_drop(make_mime_data(item)) is True
    assert widget.accepts_drop(QMimeData()) is False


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
    window._on_carry_started(item)
    window.grid.card_widgets()[0].item_dropped.emit(0, item)
    card = window.tier_list.card_at(0)
    assert card is not None and card.item is not None
    assert card.item.id == "manual:test"


def test_ribbon_export_and_settings_buttons_enabled(window: MainWindow) -> None:
    buttons = {
        button.text(): button for button in window.sidebar.findChildren(QPushButton)
    }
    assert buttons["Settings"].isEnabled() is True
    assert buttons["Export"].isEnabled() is True


def test_export_dialog_lists_formats_and_previews_path(
    window: MainWindow, tmp_path: Path
) -> None:
    settings = Settings(
        output_directory=str(tmp_path), filename_template="list_{date}"
    )
    dialog = ExportDialog(settings)
    assert "html" in [dialog._format_combo.itemText(i) for i in range(dialog._format_combo.count())]
    assert str(tmp_path) in dialog._path_label.text()
    assert "list_" in dialog._path_label.text()


def test_build_export_request_collects_state(window: MainWindow) -> None:
    window.seed_sample()
    request = window._build_export_request()
    assert len(request.image_paths) == len(window.tier_list.cards)
    assert request.attributions


def test_card_image_download_dedup(window: MainWindow, monkeypatch) -> None:
    starts: list[str] = []

    class FakeWorker:
        def __init__(self, url, cache, signals):
            self.url = url

        def start(self) -> None:
            starts.append(self.url)

    monkeypatch.setattr("tierlist.ui.main_window.ImageWorker", FakeWorker)
    url = "https://example.com/poster.jpg"
    window._fetch_card_image(url)
    window._fetch_card_image(url)
    assert starts == [url]
    window._on_card_image_ready(url, "/tmp/f.png")
    window._fetch_card_image(url)
    assert starts == [url, url]


def test_tile_image_download_dedup(window: MainWindow, monkeypatch) -> None:
    starts: list[str] = []

    class FakeWorker:
        def __init__(self, url, cache, signals):
            self.url = url

        def start(self) -> None:
            starts.append(self.url)

    monkeypatch.setattr("tierlist.ui.panels.add_items.ImageWorker", FakeWorker)
    panel = window.sidebar.add_panel
    item = MediaItem(
        id="x",
        provider="cinemeta",
        title="T",
        year=None,
        subtitle=None,
        image_url="https://example.com/a.jpg",
        page_url=None,
        media_type="movie",
    )
    tile = ResultTile(item)
    panel._load_tile_image(tile)
    panel._load_tile_image(tile)
    assert starts == ["https://example.com/a.jpg"]
    panel._on_tile_image_ready("https://example.com/a.jpg", "/tmp/f.jpg")
    panel._load_tile_image(tile)
    assert starts == ["https://example.com/a.jpg", "https://example.com/a.jpg"]


def test_keyboard_toggles_and_clears_card(window: MainWindow) -> None:
    window.seed_sample()
    widget = window.grid.card_widgets()[0]
    QTest.keyClick(widget, Qt.Key.Key_Return)
    assert window.expanded_index == 0
    widget = window.grid.card_widgets()[0]
    QTest.keyClick(widget, Qt.Key.Key_Delete)
    assert window.tier_list.card_at(0).is_empty()


def test_settings_dialog_maps_and_previews_fields(qapp) -> None:
    settings = Settings(
        output_directory="/tmp/exports", filename_template="list_{date}"
    )
    dialog = SettingsDialog(settings)
    assert dialog._output_edit.text() == "/tmp/exports"
    assert dialog._template_edit.text() == "list_{date}"
    assert dialog._preview_list.count() == 3
    assert dialog._preview_list.item(0).text().startswith("list_")
    dialog._template_edit.setText("pic_{time}")
    first_preview = dialog._preview_list.item(0).text()
    assert first_preview.startswith("pic_") and len(first_preview) == 10
    edited = dialog.settings()
    assert edited.output_directory == "/tmp/exports"
    assert edited.filename_template == "pic_{time}"
    assert edited.presentation_font == dialog._font_combo.currentFont().family()


def test_project_save_and_open_roundtrip(
    window: MainWindow, tmp_path: Path
) -> None:
    window.seed_sample()
    window.tier_list.card_at(0).description = "note A"
    window.set_grid_size(3, 2)
    manual = make_manual_item(tmp_path / "import.png")
    window._on_imported(manual)
    path = tmp_path / "project.json"
    assert window.save_project_file(path) is True
    window.new_project()
    assert all(widget.card.is_empty() for widget in window.grid.card_widgets())
    assert window.open_project_file(path) is True
    assert window.tier_list.options.columns == 3
    assert window.tier_list.options.rows == 2
    assert window.sidebar.options_panel._width_spin.value() == 3
    first = window.tier_list.card_at(0)
    assert first is not None and first.item is not None
    assert first.description == "note A"
    assert len(window.sidebar.add_panel.result_tiles()) == 1


def test_open_project_bad_file_reports_error(
    window: MainWindow, tmp_path: Path, monkeypatch
) -> None:
    path = tmp_path / "broken.json"
    path.write_text("not json", encoding="utf-8")
    errors: list[str] = []
    monkeypatch.setattr(window, "_show_project_error", errors.append)
    assert window.open_project_file(path) is False
    assert errors and "read" in errors[0]


def test_new_project_resets_everything(window: MainWindow) -> None:
    window.seed_sample()
    window.set_grid_size(6, 4)
    window.new_project()
    assert window.tier_list.options.columns == 4
    assert window.tier_list.options.rows == 5
    assert all(card.is_empty() for card in window.tier_list.cards)
    assert window.sidebar.add_panel._manual_items == []
    assert window.sidebar.options_panel._width_spin.value() == 4
