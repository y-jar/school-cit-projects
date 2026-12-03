"""Card grid widget: renders the tier list as a scrollable card grid."""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from tierlist.models import MediaItem, TierList
from tierlist.providers.cache import DiskCache
from tierlist.services.images import resolve_local_image
from tierlist.ui import theme
from tierlist.ui.card import CardWidget


class CardGrid(QWidget):
    """Scrollable grid of card widgets, rebuilt from the model on refresh."""

    card_clicked = Signal(int)
    card_double_clicked = Signal(int)
    card_delete_requested = Signal(int)
    card_item_dropped = Signal(int, object)
    card_moved = Signal(int, int)
    card_image_needed = Signal(str)

    def __init__(
        self,
        cache: DiskCache | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Create an empty grid container with an optional image cache."""
        super().__init__(parent)
        self._cache = cache
        self._cards: list[CardWidget] = []
        self._content = QWidget()
        self._content.setStyleSheet("background: transparent;")
        outer_row = QHBoxLayout(self._content)
        outer_row.setContentsMargins(0, 0, 0, 0)
        outer_row.setSpacing(0)
        outer_row.addStretch(1)
        self._grid_holder = QWidget()
        self._grid_holder.setStyleSheet("background: transparent;")
        self._grid_holder.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred
        )
        self._layout = QGridLayout(self._grid_holder)
        self._layout.setContentsMargins(0, 0, 0, 0)
        outer_row.addWidget(self._grid_holder)
        outer_row.addStretch(1)
        self._scroll = QScrollArea(self)
        self._scroll.setWidgetResizable(True)
        self._scroll.setWidget(self._content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self._scroll)

    def refresh(self, tier_list: TierList, expanded_index: int | None) -> None:
        """Rebuild the card widgets from the model."""
        self._cards.clear()
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        options = tier_list.options
        self._layout.setHorizontalSpacing(options.gap)
        self._layout.setVerticalSpacing(options.gap)
        self._scroll.setStyleSheet(
            f"QScrollArea {{ border: 1px solid {theme.BORDER};"
            f" border-radius: 8px; background: {options.background_color}; }}"
        )
        needed: set[str] = set()
        for card in tier_list.cards:
            image_path = self._resolve_image(card.item)
            if (
                image_path is None
                and card.item is not None
                and card.item.image_url
            ):
                needed.add(card.item.image_url)
            widget = CardWidget(
                card,
                options,
                expanded=card.index == expanded_index,
                image_path=image_path,
            )
            widget.clicked.connect(self.card_clicked)
            widget.double_clicked.connect(self.card_double_clicked)
            widget.delete_requested.connect(self.card_delete_requested)
            widget.item_dropped.connect(self.card_item_dropped)
            widget.card_move_requested.connect(self.card_moved)
            row = card.index // options.columns
            column = card.index % options.columns
            self._layout.addWidget(
                widget,
                row,
                column,
                Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter,
            )
            self._cards.append(widget)
        for url in needed:
            self.card_image_needed.emit(url)

    def _resolve_image(self, item: MediaItem | None) -> str | None:
        """Return a local image path for an item, or None when unresolved."""
        if self._cache is None:
            if item is not None and item.image_url and Path(item.image_url).is_file():
                return item.image_url
            return None
        return resolve_local_image(item, self._cache)

    def card_widgets(self) -> list[CardWidget]:
        """Return the card widgets in model order."""
        return list(self._cards)

    def update_card_image_by_url(self, url: str, path: str) -> None:
        """Apply a downloaded image to every card showing that URL."""
        for widget in self._cards:
            if widget.card.item is not None and widget.card.item.image_url == url:
                widget.set_image_path(path)
