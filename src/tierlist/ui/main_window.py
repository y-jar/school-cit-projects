"""Main application window and controller.

The window owns the ``TierList`` model, mutates it in controller slots,
then refreshes the grid through the single ``_refresh`` path.
"""

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from tierlist.models import MediaItem, TierList
from tierlist.providers.cache import DiskCache
from tierlist.services.media_search import MediaSearchService
from tierlist.ui import theme
from tierlist.ui.card_grid import CardGrid
from tierlist.ui.dialogs.card_editor import CardEditorDialog
from tierlist.ui.sidebar import Sidebar
from tierlist.ui.workers import ImageSignals, ImageWorker

SAMPLE_MEDIA: list[MediaItem] = [
    MediaItem(
        id="cinemeta:tt0133093",
        provider="cinemeta",
        title="The Matrix",
        year=1999,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="movie",
    ),
    MediaItem(
        id="gamelegend:hollow-knight",
        provider="gamelegend",
        title="Hollow Knight",
        year=2017,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="game",
    ),
    MediaItem(
        id="musicbrainz:kind-of-blue",
        provider="musicbrainz",
        title="Kind of Blue",
        year=1959,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="album",
    ),
    MediaItem(
        id="manual:demo",
        provider="manual",
        title="",
        year=None,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="image",
    ),
]


@dataclass
class CarriedContent:
    """The full content being carried: notes stay attached to the media."""

    item: MediaItem
    description: str = ""
    title_override: str | None = None
    year_override: int | None = None


class MainWindow(QMainWindow):
    """Top-level window owning the tier list model and its controller logic."""

    def __init__(
        self,
        search: MediaSearchService,
        cache: DiskCache,
        parent: QWidget | None = None,
    ) -> None:
        """Create the window, the model, the sidebar, and the grid."""
        super().__init__(parent)
        self.setWindowTitle("Tier List")
        self.resize(1280, 800)
        self._search = search
        self._cache = cache
        self._tier_list = TierList.create()
        self._expanded_index: int | None = None
        self._sample_cursor = 0
        self._manual_items: list[MediaItem] = []
        self._carried: CarriedContent | None = None
        self._build_ui()
        self._refresh()

    @property
    def tier_list(self) -> TierList:
        """Return the tier list model owned by the window."""
        return self._tier_list

    @property
    def expanded_index(self) -> int | None:
        """Return the index of the expanded card, or None when all are collapsed."""
        return self._expanded_index

    @property
    def carried_content(self) -> CarriedContent | None:
        """Return the content currently being carried, or None."""
        return self._carried

    def _build_ui(self) -> None:
        central = QWidget()
        outer = QHBoxLayout(central)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(12)
        self.sidebar = Sidebar(self._search, self._cache, self._tier_list)
        self.sidebar.setFixedWidth(360)
        outer.addWidget(self.sidebar)
        right = QVBoxLayout()
        right.setSpacing(8)
        self._heading_label = QLabel(self._tier_list.options.title)
        self._heading_label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 18px; font-weight: bold;"
            f" border: none; background: transparent;"
        )
        right.addWidget(self._heading_label)
        self.grid = CardGrid(self._cache)
        right.addWidget(self.grid, 1)
        outer.addLayout(right, 1)
        self.setCentralWidget(central)
        self._connect_actions()
        self._build_test_menu()
        escape = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        escape.activated.connect(self._on_escape)

    def _connect_actions(self) -> None:
        self.grid.card_clicked.connect(self._toggle_expanded)
        self.grid.card_double_clicked.connect(self._open_editor)
        self.grid.card_delete_requested.connect(self._clear_card)
        self.grid.card_item_dropped.connect(self._on_item_dropped)
        self.grid.card_image_needed.connect(self._fetch_card_image)
        self.sidebar.carry_started.connect(self._on_carry_started)
        self.sidebar.imported.connect(self._on_imported)
        self.sidebar.options_changed.connect(self._on_options_changed)
        self.sidebar.size_changed.connect(self.set_grid_size)

    def _build_test_menu(self) -> None:
        test_menu = self.menuBar().addMenu("&Test")
        seed_action = QAction("Fill next empty card with sample media", self)
        seed_action.triggered.connect(self.seed_sample)
        test_menu.addAction(seed_action)

    def seed_sample(self) -> None:
        """Assign the next sample media item to the first empty card."""
        index = self._tier_list.first_empty_index()
        if index is None:
            return
        item = SAMPLE_MEDIA[self._sample_cursor % len(SAMPLE_MEDIA)]
        self._sample_cursor += 1
        self._tier_list.assign(index, item)
        self._refresh()

    def set_grid_size(self, columns: int, rows: int) -> None:
        """Set the grid size and refresh."""
        self._tier_list.resize(columns, rows)
        self._refresh()

    def _on_carry_started(self, item: MediaItem) -> None:
        """Adopt a dragged item as fresh content, keeping a re-grabbed carry intact."""
        if self._carried is not None and self._carried.item.id == item.id:
            return
        self._set_carry(CarriedContent(item=item))

    def _on_escape(self) -> None:
        """Cancel the carry when one is active."""
        if self._carried is not None:
            self._set_carry(None)

    def _on_item_dropped(self, index: int, item: MediaItem) -> None:
        """Place carried content; a filled card's content becomes the new carry."""
        card = self._tier_list.card_at(index)
        if card is None:
            return
        carried = self._carried
        if carried is None or carried.item.id != item.id:
            carried = CarriedContent(item=item)
        if card.is_empty():
            self._tier_list.assign_content(
                index,
                carried.item,
                carried.description,
                carried.title_override,
                carried.year_override,
            )
            self._set_carry(None)
        else:
            displaced = CarriedContent(
                item=card.item,
                description=card.description,
                title_override=card.title_override,
                year_override=card.year_override,
            )
            self._tier_list.assign_content(
                index,
                carried.item,
                carried.description,
                carried.title_override,
                carried.year_override,
            )
            self._set_carry(displaced)
        self._refresh()

    def _set_carry(self, content: CarriedContent | None) -> None:
        """Update the carry state, the status hint, and the carry strip."""
        self._carried = content
        if content is None:
            self.statusBar().clearMessage()
            self.sidebar.set_carried(None)
            return
        title = content.item.title or "Untitled"
        self.statusBar().showMessage(f"Carrying: {title} (drop on a card, Esc to cancel)")
        self.sidebar.set_carried(content.item)

    def _on_imported(self, item: MediaItem) -> None:
        """Store an imported item and show it in the Custom tab."""
        self._manual_items.append(item)
        self.sidebar.set_manual_items(self._manual_items)
        self.sidebar.select_category("custom")

    def _on_options_changed(self) -> None:
        self._refresh()

    def _toggle_expanded(self, index: int) -> None:
        if self._tier_list.card_at(index) is None:
            return
        if self._expanded_index == index:
            self._expanded_index = None
        else:
            self._expanded_index = index
        self._refresh()

    def _open_editor(self, index: int) -> None:
        card = self._tier_list.card_at(index)
        if card is None:
            return
        dialog = CardEditorDialog(card, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dialog.apply_to(card)
            self._refresh()

    def _clear_card(self, index: int) -> None:
        self._tier_list.clear(index)
        if self._expanded_index == index:
            self._expanded_index = None
        self._refresh()

    def _fetch_card_image(self, url: str) -> None:
        """Download a card image off the UI thread and apply it on arrival."""
        signals = ImageSignals(self)
        signals.ready.connect(self._on_card_image_ready)
        worker = ImageWorker(url, self._cache, signals)
        worker.start()

    def _on_card_image_ready(self, url: str, path: str) -> None:
        self.grid.update_card_image_by_url(url, path)

    def _refresh(self) -> None:
        """The single refresh path after any model mutation."""
        self._heading_label.setText(self._tier_list.options.title)
        self.grid.refresh(self._tier_list, self._expanded_index)
