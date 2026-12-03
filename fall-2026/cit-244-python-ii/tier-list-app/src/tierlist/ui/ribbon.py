"""Sidebar ribbon: panel tabs plus standing Export and Settings actions."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QWidget

from tierlist.ui import theme

TAB_LABELS = ("Add items", "Options")


class RibbonBar(QWidget):
    """The ribbon at the top of the sidebar."""

    tab_changed = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Create the tabs and the standing, disabled actions."""
        super().__init__(parent)
        self._buttons: list[QPushButton] = []
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        for index, label in enumerate(TAB_LABELS):
            button = QPushButton(label)
            button.setCheckable(True)
            button.setStyleSheet(
                f"QPushButton:checked {{ border: 1px solid {theme.ACCENT};"
                f" color: {theme.TEXT}; background: {theme.SURFACE_HOVER}; }}"
            )
            button.clicked.connect(lambda _checked=False, i=index: self.select(i))
            layout.addWidget(button)
            self._buttons.append(button)
        layout.addStretch(1)
        self._export_button = QPushButton("Export")
        self._export_button.setEnabled(False)
        self._export_button.setToolTip("Export arrives with the export stage.")
        self._settings_button = QPushButton("Settings")
        self._settings_button.setEnabled(False)
        self._settings_button.setToolTip("Settings arrives with the persistence stage.")
        layout.addWidget(self._export_button)
        layout.addWidget(self._settings_button)
        self.select(0)

    def select(self, index: int) -> None:
        """Activate one tab and emit the change."""
        for position, button in enumerate(self._buttons):
            button.setChecked(position == index)
        self.tab_changed.emit(index)
