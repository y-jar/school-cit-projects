"""Card widget: one grid cell in the tier grid."""

from pathlib import Path

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QStackedLayout,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from tierlist.models import Card, PresentationOptions
from tierlist.ui import theme
from tierlist.ui.dragdrop import (
    MIME_TYPE,
    DragPayload,
    decode_payload,
    run_drag,
    should_start_drag,
)

CARD_WIDTH = 200
IMAGE_WIDTH = 184
IMAGE_HEIGHT = 150


def make_placeholder_pixmap(text: str, width: int, height: int) -> QPixmap:
    """Render a flat placeholder tile with the first letter of the title."""
    pixmap = QPixmap(width, height)
    pixmap.fill(QColor(theme.SURFACE_HOVER))
    painter = QPainter(pixmap)
    font = QFont()
    font.setPointSize(40)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor(theme.ACCENT))
    initial = text[:1].upper() if text else "?"
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, initial)
    painter.end()
    return pixmap


class CardWidget(QFrame):
    """A single tier grid cell that toggles, edits, clears, drags, and drops."""

    clicked = Signal(int)
    double_clicked = Signal(int)
    delete_requested = Signal(int)
    item_dropped = Signal(int, object)
    card_move_requested = Signal(int, int)

    def __init__(
        self,
        card: Card,
        options: PresentationOptions,
        expanded: bool = False,
        image_path: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Build the card view for one model card."""
        super().__init__(parent)
        self._card = card
        self._index = card.index
        self._options = options
        self._expanded = expanded
        self._image_path = image_path
        self._drop_hover = False
        self._press_pos: QPoint | None = None
        self.setAcceptDrops(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setObjectName("card")
        self.setFixedWidth(CARD_WIDTH)
        self._build()
        self._apply_state()

    @property
    def card(self) -> Card:
        """Return the model card rendered by this widget."""
        return self._card

    def set_image_path(self, path: str) -> None:
        """Show a local image file on the card."""
        self._image_path = path
        self._load_image()

    def _build(self) -> None:
        stack = QStackedLayout(self)
        stack.addWidget(self._build_empty_page())
        stack.addWidget(self._build_filled_page())
        self._delete_button = QToolButton(self)
        self._delete_button.setText("×")
        self._delete_button.setToolTip("Clear card")
        self._delete_button.setFixedSize(22, 22)
        self._delete_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self._delete_button.setVisible(False)
        self._delete_button.clicked.connect(
            lambda: self.delete_requested.emit(self._index)
        )
        self._number_label = QLabel(str(self._index + 1), self)
        self._number_label.setObjectName("number")
        self._number_label.setVisible(False)
        self.setStyleSheet(self._style_sheet())

    def _build_empty_page(self) -> QFrame:
        page = QFrame()
        layout = QVBoxLayout(page)
        plus = QLabel("+")
        plus.setObjectName("plus")
        plus.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addStretch(1)
        layout.addWidget(plus)
        layout.addStretch(1)
        return page

    def _build_filled_page(self) -> QFrame:
        page = QFrame()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        self._image_label = QLabel()
        self._image_label.setFixedSize(IMAGE_WIDTH, IMAGE_HEIGHT)
        self._image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title_label = QLabel()
        self._title_label.setObjectName("title")
        self._title_label.setWordWrap(True)
        self._year_label = QLabel()
        self._year_label.setObjectName("year")
        self._description_label = QLabel()
        self._description_label.setObjectName("description")
        self._description_label.setWordWrap(True)
        layout.addWidget(self._image_label)
        layout.addWidget(self._title_label)
        layout.addWidget(self._year_label)
        layout.addWidget(self._description_label)
        layout.addStretch(1)
        return page

    def _style_sheet(self) -> str:
        if self._drop_hover:
            border = f"2px solid {theme.ACCENT}"
        elif self._expanded:
            border = f"1px solid {theme.ACCENT}"
        else:
            border = f"1px solid {theme.BORDER}"
        return (
            f"QFrame#card {{ background: {theme.SURFACE};"
            f" border: {border}; border-radius: 8px; }}"
            f"QFrame#card:hover {{ background: {theme.SURFACE_HOVER}; }}"
            f"QLabel#plus {{ color: {theme.FAINT}; font-size: 28px;"
            f" border: none; background: transparent; }}"
            f"QLabel#title {{ color: {theme.TEXT}; font-weight: 600;"
            f" border: none; background: transparent; }}"
            f"QLabel#year {{ color: {theme.MUTED};"
            f" border: none; background: transparent; }}"
            f"QLabel#description {{ color: {theme.MUTED};"
            f" border: none; background: transparent; }}"
            f"QLabel#number {{ color: {theme.ACCENT}; font-weight: bold;"
            f" border: none; background: transparent; }}"
            f"QFrame#card:focus {{ border: 1px solid {theme.ACCENT}; }}"
            f"QLabel {{ border: none; background: transparent; }}"
            f"QToolButton {{ background: transparent; border: none;"
            f" color: {theme.MUTED}; font-size: 14px; font-weight: bold; }}"
            f"QToolButton:hover {{ color: {theme.TEXT}; }}"
        )

    def _apply_state(self) -> None:
        stack = self.layout()
        if isinstance(stack, QStackedLayout):
            stack.setCurrentIndex(1 if not self._card.is_empty() else 0)
        self._delete_button.setVisible(False)
        if self._card.is_empty():
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self._number_label.setVisible(False)
            return
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._title_label.setText(self._card.display_title)
        self._title_label.setVisible(self._options.show_titles)
        year = self._card.display_year
        self._year_label.setText(str(year) if year is not None else "")
        self._description_label.setText(self._card.description)
        self._description_label.setVisible(self._expanded)
        self._number_label.setVisible(self._options.show_numbers)
        self._load_image()

    def _load_image(self) -> None:
        if self._card.is_empty():
            return
        if self._image_path is not None and Path(self._image_path).is_file():
            self._image_label.setPixmap(QPixmap(self._image_path))
            return
        self._image_label.setPixmap(
            make_placeholder_pixmap(self._card.display_title, IMAGE_WIDTH, IMAGE_HEIGHT)
        )

    def accepts_drop(self, mime) -> bool:
        """Report whether the MIME data carries a tier list media payload."""
        return mime.hasFormat(MIME_TYPE)

    def _set_drop_hover(self, active: bool) -> None:
        if self._drop_hover == active:
            return
        self._drop_hover = active
        self.setStyleSheet(self._style_sheet())

    def dragEnterEvent(self, event) -> None:
        if self.accepts_drop(event.mimeData()):
            event.acceptProposedAction()
            self._set_drop_hover(True)
        super().dragEnterEvent(event)

    def dragMoveEvent(self, event) -> None:
        if self.accepts_drop(event.mimeData()):
            event.acceptProposedAction()
        super().dragMoveEvent(event)

    def dragLeaveEvent(self, event) -> None:
        self._set_drop_hover(False)
        super().dragLeaveEvent(event)

    def dropEvent(self, event) -> None:
        self._set_drop_hover(False)
        if not self.accepts_drop(event.mimeData()):
            super().dropEvent(event)
            return
        payload = decode_payload(event.mimeData())
        if payload is None:
            event.ignore()
            return
        event.acceptProposedAction()
        self._route_payload(payload)

    def _route_payload(self, payload: DragPayload) -> None:
        """Emit a placement or a card move depending on the payload origin."""
        if payload.source_index is None:
            self.item_dropped.emit(self._index, payload.item)
        else:
            self.card_move_requested.emit(payload.source_index, self._index)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and not self._card.is_empty():
            self._press_pos = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if not should_start_drag(self._press_pos, event):
            return
        self._press_pos = None
        run_drag(self, self._card.item, self._image_label.pixmap(), self._index)
        return

    def mouseReleaseEvent(self, event) -> None:
        pressed = self._press_pos is not None
        self._press_pos = None
        if (
            event.button() == Qt.MouseButton.LeftButton
            and pressed
            and not self._card.is_empty()
        ):
            self.clicked.emit(self._index)
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and not self._card.is_empty():
            self.double_clicked.emit(self._index)
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            if not self._card.is_empty():
                self.clicked.emit(self._index)
            event.accept()
            return
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if not self._card.is_empty():
                self.delete_requested.emit(self._index)
            event.accept()
            return
        super().keyPressEvent(event)

    def enterEvent(self, event) -> None:
        if not self._card.is_empty():
            self._delete_button.setVisible(True)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._delete_button.setVisible(False)
        super().leaveEvent(event)

    def resizeEvent(self, event) -> None:
        self._delete_button.move(self.width() - self._delete_button.width() - 4, 4)
        self._number_label.move(4, 4)
        super().resizeEvent(event)
