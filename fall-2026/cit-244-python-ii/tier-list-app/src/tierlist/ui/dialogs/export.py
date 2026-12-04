"""Export dialog: pick a format and see where the result will land."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from tierlist.services.export import available_formats, preview_output_path
from tierlist.services.settings import Settings

FORMAT_HINTS = {
    "html": "A folder with index.html, card pages, data.json, and assets.",
    "pdf": "A single landscape PDF page with the grid replica.",
    "png": "A single PNG image with the grid replica.",
}


def _hint(format_name: str) -> str:
    return FORMAT_HINTS.get(format_name, "")


class ExportDialog(QDialog):
    """Modal chooser for the export format."""

    def __init__(self, settings: Settings, parent: QWidget | None = None) -> None:
        """Build the format picker and the resolved-path preview."""
        super().__init__(parent)
        self.setWindowTitle("Export")
        self.setMinimumWidth(520)
        self._settings = settings
        self._formats = available_formats()

        self._format_combo = QComboBox()
        self._format_combo.addItems(self._formats)
        self._format_combo.currentTextChanged.connect(self._refresh_preview)

        self._hint_label = QLabel(_hint(self._format_combo.currentText()))
        self._hint_label.setWordWrap(True)
        self._hint_label.setStyleSheet("color: #888888;")

        self._path_label = QLabel()
        self._path_label.setWordWrap(True)
        self._path_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        form = QFormLayout()
        form.addRow("Format", self._format_combo)
        form.addRow("", self._hint_label)
        form.addRow("Will write", self._path_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        if not self._formats:
            buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
            self._hint_label.setText("No export format is available.")

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self._refresh_preview(self._format_combo.currentText())

    def format_name(self) -> str:
        """Return the selected format name."""
        return self._format_combo.currentText()

    def _refresh_preview(self, format_name: str) -> None:
        """Update the resolved path preview for the selected format."""
        if not format_name:
            self._path_label.setText("")
            return
        self._path_label.setText(preview_output_path(self._settings, format_name))
