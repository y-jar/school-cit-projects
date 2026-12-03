"""Main application window and controller.

The window owns the ``TierList`` model, mutates it in controller slots,
then refreshes the grid through the single ``_refresh`` path.
"""

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from tierlist.models import (
    MAX_COLUMNS,
    MAX_ROWS,
    MIN_COLUMNS,
    MIN_ROWS,
    MediaItem,
    TierList,
)
from tierlist.ui.card_grid import CardGrid
from tierlist.ui.dialogs.card_editor import CardEditorDialog

SAMPLE_MEDIA: list[MediaItem] = [
    MediaItem(
        id="tmdb:603",
        provider="tmdb",
        title="The Matrix",
        year=1999,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="movie",
    ),
    MediaItem(
        id="igdb:1030",
        provider="igdb",
        title="Hollow Knight",
        year=2017,
        subtitle=None,
        image_url=None,
        page_url=None,
        media_type="game",
    ),
    MediaItem(
        id="lastfm:album:kind-of-blue",
        provider="lastfm",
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


class MainWindow(QMainWindow):
    """Top-level window owning the tier list model and its controller logic."""

    def __init__(self) -> None:
        """Create the window, the model, the grid, and the size controls."""
        super().__init__()
        self.setWindowTitle("Tier List")
        self.resize(1280, 800)
        self._tier_list = TierList.create()
        self._expanded_index: int | None = None
        self._sample_cursor = 0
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

    def _build_ui(self) -> None:
        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(12)
        outer.addLayout(self._build_size_controls())
        self.grid = CardGrid()
        self.grid.card_clicked.connect(self._toggle_expanded)
        self.grid.card_double_clicked.connect(self._open_editor)
        self.grid.card_delete_requested.connect(self._clear_card)
        outer.addWidget(self.grid, 1)
        self.setCentralWidget(central)
        self._build_test_menu()

    def _build_size_controls(self) -> QHBoxLayout:
        """Temporary width and height controls until the Options panel lands."""
        row = QHBoxLayout()
        row.setSpacing(8)
        width_label = QLabel("Width")
        self._width_spin = QSpinBox()
        self._width_spin.setRange(MIN_COLUMNS, MAX_COLUMNS)
        self._width_spin.setValue(self._tier_list.options.columns)
        self._width_spin.valueChanged.connect(self._set_columns)
        height_label = QLabel("Height")
        self._height_spin = QSpinBox()
        self._height_spin.setRange(MIN_ROWS, MAX_ROWS)
        self._height_spin.setValue(self._tier_list.options.rows)
        self._height_spin.valueChanged.connect(self._set_rows)
        row.addWidget(width_label)
        row.addWidget(self._width_spin)
        row.addWidget(height_label)
        row.addWidget(self._height_spin)
        row.addStretch(1)
        return row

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
        """Set the grid size, sync the size controls, and refresh."""
        self._tier_list.resize(columns, rows)
        self._width_spin.setValue(self._tier_list.options.columns)
        self._height_spin.setValue(self._tier_list.options.rows)
        self._refresh()

    def _set_columns(self, value: int) -> None:
        self.set_grid_size(value, self._tier_list.options.rows)

    def _set_rows(self, value: int) -> None:
        self.set_grid_size(self._tier_list.options.columns, value)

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

    def _refresh(self) -> None:
        """The single refresh path after any model mutation."""
        self.grid.refresh(self._tier_list, self._expanded_index)
