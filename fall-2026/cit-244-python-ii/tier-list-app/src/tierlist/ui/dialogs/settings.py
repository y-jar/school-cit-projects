"""Settings dialog: output directory, filename template, presentation font."""

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFontComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from tierlist.services.filenames import preview_names
from tierlist.services.settings import Settings

TOKEN_BUTTONS = ("{date}", "{time}", "{spacer}")
SAMPLE_TEXT = "The quick brown fox jumps over the lazy dog 0123456789"


class SettingsDialog(QDialog):
    """Modal editor for user settings."""

    def __init__(self, settings: Settings, parent: QWidget | None = None) -> None:
        """Pre-fill the dialog from the given settings."""
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(520)
        self._original = settings

        self._output_edit = QLineEdit(settings.output_directory)
        self._output_edit.setPlaceholderText("Defaults to the documents folder")
        browse_button = QPushButton("Browse...")
        browse_button.clicked.connect(self._on_browse)
        output_row = QWidget()
        output_layout = QHBoxLayout(output_row)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(6)
        output_layout.addWidget(self._output_edit, 1)
        output_layout.addWidget(browse_button)

        self._template_edit = QLineEdit(settings.filename_template)
        self._template_edit.textChanged.connect(self._refresh_preview)
        template_row = QWidget()
        template_layout = QHBoxLayout(template_row)
        template_layout.setContentsMargins(0, 0, 0, 0)
        template_layout.setSpacing(4)
        template_layout.addWidget(self._template_edit, 1)
        for token in TOKEN_BUTTONS:
            token_button = QPushButton(token)
            token_button.clicked.connect(
                lambda _checked=False, t=token: self._template_edit.insert(t)
            )
            template_layout.addWidget(token_button)

        self._preview_label = QLabel("Preview of resolved names:")
        self._preview_list = QListWidget()

        self._font_combo = QFontComboBox()
        if settings.presentation_font:
            self._font_combo.setCurrentFont(QFont(settings.presentation_font))
        self._font_combo.currentFontChanged.connect(self._on_font_changed)
        self._sample_label = QLabel(SAMPLE_TEXT)
        self._sample_label.setWordWrap(True)
        self._on_font_changed(self._font_combo.currentFont())

        form = QFormLayout()
        form.addRow("Output directory", output_row)
        form.addRow("Filename template", template_row)
        form.addRow("Presentation font", self._font_combo)
        form.addRow(self._preview_label)
        form.addRow(self._preview_list)
        form.addRow("Font sample", self._sample_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)
        self._refresh_preview()

    def settings(self) -> Settings:
        """Return the edited settings."""
        return Settings(
            output_directory=self._output_edit.text().strip(),
            filename_template=self._template_edit.text(),
            presentation_font=self._font_combo.currentFont().family(),
        )

    def _on_browse(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self, "Choose output directory", self._output_edit.text().strip()
        )
        if directory:
            self._output_edit.setText(directory)

    def _refresh_preview(self) -> None:
        self._preview_list.clear()
        for name in preview_names(self._template_edit.text(), count=3):
            self._preview_list.addItem(name)

    def _on_font_changed(self, font: QFont) -> None:
        sample = QFont(font)
        sample.setPointSize(12)
        self._sample_label.setFont(sample)
