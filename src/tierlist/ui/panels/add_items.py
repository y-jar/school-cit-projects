"""Add items panel: category tabs, search, results, carry, and Import image."""

from pathlib import Path

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from tierlist.config import ASSETS_DIR
from tierlist.models import MediaItem
from tierlist.providers.cache import DiskCache
from tierlist.services.media_import import import_media_file
from tierlist.services.media_search import MediaSearchService
from tierlist.ui import theme
from tierlist.ui.card import make_placeholder_pixmap
from tierlist.ui.dragdrop import run_drag, should_start_drag
from tierlist.ui.workers import ImageSignals, ImageWorker, SearchSignals, SearchWorker

CATEGORIES = ("movies", "tv", "games", "books", "music", "archive", "custom")
CATEGORY_LABELS = {
    "movies": "Movies",
    "tv": "TV",
    "games": "Games",
    "books": "Books",
    "music": "Music",
    "archive": "Archive",
    "custom": "Custom",
}
RESULT_COLUMNS = 2
TILE_IMAGE_WIDTH = 114
TILE_IMAGE_HEIGHT = 150
CARRY_IMAGE_SIZE = 48
IMAGE_FILTER = "Images (*.png *.jpg *.jpeg *.webp *.gif)"


class ResultTile(QFrame):
    """One search result tile with a thumbnail and a drag source."""

    carry_started = Signal(object)

    def __init__(self, item: MediaItem, parent: QWidget | None = None) -> None:
        """Build the tile for one media item."""
        super().__init__(parent)
        self._item = item
        self._press_pos: QPoint | None = None
        self.setObjectName("tile")
        self.setFixedWidth(130)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        self._image_label = QLabel()
        self._image_label.setFixedSize(TILE_IMAGE_WIDTH, TILE_IMAGE_HEIGHT)
        self._image_label.setScaledContents(True)
        self._image_label.setPixmap(
            make_placeholder_pixmap(item.title, TILE_IMAGE_WIDTH, TILE_IMAGE_HEIGHT)
        )
        title = QLabel(item.title or "Untitled")
        title.setWordWrap(True)
        title.setMaximumHeight(48)
        layout.addWidget(self._image_label)
        layout.addWidget(title)
        self.setStyleSheet(
            f"QFrame#tile {{ background: {theme.SURFACE};"
            f" border: 1px solid {theme.BORDER}; border-radius: 6px; }}"
            f"QFrame#tile:hover {{ background: {theme.SURFACE_HOVER}; }}"
        )

    @property
    def item(self) -> MediaItem:
        """Return the media item shown by this tile."""
        return self._item

    def set_image(self, path: str) -> None:
        """Show a local image file on the tile."""
        self._image_label.setPixmap(QPixmap(path))

    def pixmap(self) -> QPixmap | None:
        """Return the tile's current thumbnail."""
        return self._image_label.pixmap()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_pos = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if not should_start_drag(self._press_pos, event):
            return
        self._press_pos = None
        self.carry_started.emit(self._item)
        run_drag(self, self._item, self._image_label.pixmap())


class CarryStrip(QFrame):
    """Shows the carried item and can be dragged onto a card again."""

    carry_started = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Build a hidden carry strip."""
        super().__init__(parent)
        self._item: MediaItem | None = None
        self._press_pos: QPoint | None = None
        self.setObjectName("carry")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        self._image_label = QLabel()
        self._image_label.setFixedSize(CARRY_IMAGE_SIZE, CARRY_IMAGE_SIZE)
        self._image_label.setScaledContents(True)
        self._title_label = QLabel()
        self._hint_label = QLabel("Esc to cancel")
        self._hint_label.setStyleSheet(f"color: {theme.MUTED};")
        layout.addWidget(self._image_label)
        layout.addWidget(self._title_label, 1)
        layout.addWidget(self._hint_label)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            f"QFrame#carry {{ background: {theme.SURFACE};"
            f" border: 1px dashed {theme.ACCENT}; border-radius: 6px; }}"
        )
        self.setVisible(False)

    def set_item(self, item: MediaItem, pixmap: QPixmap | None) -> None:
        """Show the carried item with its thumbnail."""
        self._item = item
        self._title_label.setText(item.title or "Untitled")
        if pixmap is not None and not pixmap.isNull():
            self._image_label.setPixmap(pixmap)
        else:
            self._image_label.setPixmap(
                make_placeholder_pixmap(item.title, CARRY_IMAGE_SIZE, CARRY_IMAGE_SIZE)
            )
        self.setVisible(True)

    def clear(self) -> None:
        """Hide the strip and forget the carried item."""
        self._item = None
        self.setVisible(False)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_pos = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._item is None or not should_start_drag(self._press_pos, event):
            return
        self._press_pos = None
        self.carry_started.emit(self._item)
        run_drag(self, self._item, self._image_label.pixmap())


class AddItemsPanel(QWidget):
    """The Add items panel: category tabs, search, results, and Import image."""

    carry_started = Signal(object)
    imported = Signal(object)

    def __init__(
        self,
        service: MediaSearchService,
        cache: DiskCache,
        assets_dir: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Create the panel with its category tabs, search, and results area."""
        super().__init__(parent)
        self._service = service
        self._cache = cache
        self._assets_dir = assets_dir or ASSETS_DIR
        self._manual_items: list[MediaItem] = []
        self._tiles: list[ResultTile] = []
        self._generation = 0
        self._pending_tile_images: set[str] = set()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._category_tabs = QTabWidget()
        for category in CATEGORIES:
            page = QWidget()
            self._category_tabs.addTab(page, CATEGORY_LABELS[category])
        self._category_tabs.currentChanged.connect(self._on_category_changed)
        layout.addWidget(self._category_tabs)

        self._search_row = QWidget()
        search_layout = QHBoxLayout(self._search_row)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(6)
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText("Search media...")
        self._search_edit.returnPressed.connect(self.run_search)
        self._search_button = QPushButton("Search")
        self._search_button.clicked.connect(self.run_search)
        search_layout.addWidget(self._search_edit, 1)
        search_layout.addWidget(self._search_button)
        layout.addWidget(self._search_row)

        self._import_button = QPushButton("Import image")
        self._import_button.clicked.connect(self._on_import_clicked)
        layout.addWidget(self._import_button)

        self.carry_strip = CarryStrip()
        self.carry_strip.carry_started.connect(self.carry_started.emit)
        layout.addWidget(self.carry_strip)

        self._status_label = QLabel("")
        self._status_label.setStyleSheet(f"color: {theme.MUTED};")
        layout.addWidget(self._status_label)

        self._results_content = QWidget()
        self._results_content.setStyleSheet("background: transparent;")
        self._results_layout = QGridLayout(self._results_content)
        self._results_layout.setContentsMargins(0, 0, 0, 0)
        self._results_layout.setSpacing(8)
        self._results_scroll = QScrollArea()
        self._results_scroll.setWidgetResizable(True)
        self._results_scroll.setWidget(self._results_content)
        self._results_scroll.setStyleSheet(
            f"QScrollArea {{ border: 1px solid {theme.BORDER};"
            f" border-radius: 6px; background: {theme.BACKGROUND}; }}"
        )
        layout.addWidget(self._results_scroll, 1)

        self._on_category_changed(0)

    def current_category(self) -> str:
        """Return the active category name."""
        return CATEGORIES[self._category_tabs.currentIndex()]

    def select_category(self, category: str) -> None:
        """Activate a category tab by name."""
        if category in CATEGORIES:
            self._category_tabs.setCurrentIndex(CATEGORIES.index(category))

    def result_tiles(self) -> list[ResultTile]:
        """Return the current result tiles in order."""
        return list(self._tiles)

    def set_manual_items(self, items: list[MediaItem]) -> None:
        """Store the session's manual items and refresh the Custom tab."""
        self._manual_items = list(items)
        if self.current_category() == "custom":
            self._render_items(self._manual_items, f"{len(items)} imported item(s).")

    def set_carried(self, item: MediaItem | None) -> None:
        """Show or clear the carry strip from the window's carry state."""
        if item is None:
            self.carry_strip.clear()
            return
        pixmap = None
        if item.image_url:
            local = Path(item.image_url)
            if local.is_file():
                pixmap = QPixmap(str(local))
            else:
                cached = self._cache.get_image_path(item.image_url)
                if cached is not None:
                    pixmap = QPixmap(str(cached))
        self.carry_strip.set_item(item, pixmap)

    def run_search(self) -> None:
        """Start a search for the current category and query."""
        category = self.current_category()
        query = self._search_edit.text().strip()
        if category == "custom" or not query:
            return
        message = self._service.missing_credentials_message(category)
        if message is not None:
            self._status_label.setText("")
            self._render_message(message)
            return
        self._generation += 1
        generation = self._generation
        self._status_label.setText("Searching...")
        self._search_button.setEnabled(False)
        signals = SearchSignals(self)
        signals.finished.connect(
            lambda items: self._on_results(generation, items)
        )
        signals.failed.connect(
            lambda message: self._on_search_failed(generation, message)
        )
        worker = SearchWorker(self._service, category, query, 1, signals)
        worker.start()

    def _on_results(self, generation: int, items: list[MediaItem]) -> None:
        if generation != self._generation:
            return
        self._search_button.setEnabled(True)
        if not items:
            self._status_label.setText("No results found.")
            self._render_message("No results. Refine the query or import an image.")
            return
        self._status_label.setText(f"{len(items)} results.")
        self._render_items(items, attribution=self._service.attribution_for(self.current_category()))

    def _on_search_failed(self, generation: int, message: str) -> None:
        if generation != self._generation:
            return
        self._search_button.setEnabled(True)
        self._status_label.setText("")
        self._render_message(message)

    def _on_category_changed(self, index: int) -> None:
        category = CATEGORIES[index]
        self._search_row.setVisible(category != "custom")
        if category == "custom":
            self._status_label.setText(f"{len(self._manual_items)} imported item(s).")
            self._render_items(self._manual_items)
            return
        message = self._service.missing_credentials_message(category)
        if message is not None:
            self._status_label.setText("")
            self._render_message(message)
            return
        self._status_label.setText("")
        self._render_message("Type a search and press Enter.")

    def _render_message(self, message: str) -> None:
        self._clear_results()
        label = QLabel(message)
        label.setWordWrap(True)
        label.setStyleSheet(f"color: {theme.MUTED};")
        self._results_layout.addWidget(label, 0, 0)

    def _render_items(self, items: list[MediaItem], attribution: str | None = None) -> None:
        self._clear_results()
        for position, item in enumerate(items):
            tile = ResultTile(item)
            tile.carry_started.connect(self.carry_started.emit)
            row = position // RESULT_COLUMNS
            column = position % RESULT_COLUMNS
            self._results_layout.addWidget(tile, row, column)
            self._tiles.append(tile)
            self._load_tile_image(tile)
        if attribution:
            label = QLabel(attribution)
            label.setWordWrap(True)
            label.setStyleSheet(f"color: {theme.FAINT};")
            span = RESULT_COLUMNS if len(items) else 1
            self._results_layout.addWidget(
                label, (len(items) + RESULT_COLUMNS - 1) // RESULT_COLUMNS, 0, 1, span
            )

    def _clear_results(self) -> None:
        self._tiles.clear()
        while self._results_layout.count():
            layout_item = self._results_layout.takeAt(0)
            widget = layout_item.widget()
            if widget is not None:
                widget.deleteLater()

    def _load_tile_image(self, tile: ResultTile) -> None:
        item = tile.item
        if not item.image_url:
            return
        local = Path(item.image_url)
        if local.is_file():
            tile.set_image(str(local))
            return
        cached = self._cache.get_image_path(item.image_url)
        if cached is not None:
            tile.set_image(str(cached))
            return
        if item.image_url in self._pending_tile_images:
            return
        self._pending_tile_images.add(item.image_url)
        signals = ImageSignals(self)
        signals.ready.connect(self._on_tile_image_ready)
        signals.failed.connect(self._on_tile_image_failed)
        worker = ImageWorker(item.image_url, self._cache, signals)
        worker.start()

    def _on_tile_image_ready(self, url: str, path: str) -> None:
        self._pending_tile_images.discard(url)
        for tile in self._tiles:
            if tile.item.image_url == url:
                tile.set_image(path)

    def _on_tile_image_failed(self, url: str) -> None:
        self._pending_tile_images.discard(url)

    def _on_import_clicked(self) -> None:
        path_text, _filter = QFileDialog.getOpenFileName(
            self, "Import image", "", IMAGE_FILTER
        )
        if not path_text:
            return
        result = import_media_file(Path(path_text), self._assets_dir)
        self._status_label.setText(result.message)
        if result.ok and result.item is not None:
            self.imported.emit(result.item)
