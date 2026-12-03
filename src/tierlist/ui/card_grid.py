"""Card grid widget: renders the tier list as a scrollable card grid."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from tierlist.models import TierList
from tierlist.ui import theme
from tierlist.ui.card import CardWidget


class CardGrid(QWidget):
    """Scrollable grid of card widgets, rebuilt from the model on refresh."""

    card_clicked = Signal(int)
    card_double_clicked = Signal(int)
    card_delete_requested = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Create an empty grid container."""
        super().__init__(parent)
        self._cards: list[CardWidget] = []
        self._content = QWidget()
        self._content.setStyleSheet("background: transparent;")
        self._layout = QGridLayout(self._content)
        self._layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._content)
        scroll.setStyleSheet(
            f"QScrollArea {{ border: 1px solid {theme.BORDER};"
            f" border-radius: 8px; background: {theme.BACKGROUND}; }}"
        )
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def refresh(self, tier_list: TierList, expanded_index: int | None) -> None:
        """Rebuild the card widgets from the model."""
        self._cards.clear()
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        gap = tier_list.options.gap
        self._layout.setHorizontalSpacing(gap)
        self._layout.setVerticalSpacing(gap)
        for card in tier_list.cards:
            widget = CardWidget(card, expanded=card.index == expanded_index)
            widget.clicked.connect(self.card_clicked)
            widget.double_clicked.connect(self.card_double_clicked)
            widget.delete_requested.connect(self.card_delete_requested)
            row = card.index // tier_list.options.columns
            column = card.index % tier_list.options.columns
            self._layout.addWidget(
                widget, row, column, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter
            )
            self._cards.append(widget)

    def card_widgets(self) -> list[CardWidget]:
        """Return the card widgets in model order."""
        return list(self._cards)
