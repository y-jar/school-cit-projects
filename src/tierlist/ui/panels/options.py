"""Options panel: presentation controls that mutate the project's options."""

from PySide6.QtCore import QSignalBlocker, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)

from tierlist.models import (
    MAX_COLUMNS,
    MAX_GAP,
    MAX_ROWS,
    MIN_COLUMNS,
    MIN_GAP,
    MIN_ROWS,
    TierList,
)


class OptionsPanel(QWidget):
    """Presentation options for the project, applied on change."""

    options_changed = Signal()
    size_changed = Signal(int, int)

    def __init__(self, tier_list: TierList, parent: QWidget | None = None) -> None:
        """Build the controls pre-filled from the project's options."""
        super().__init__(parent)
        self._tier_list = tier_list
        options = tier_list.options

        self._title_edit = QLineEdit(options.title)
        self._title_edit.editingFinished.connect(self._on_title_changed)

        self._show_titles_check = QCheckBox("Show titles")
        self._show_titles_check.setChecked(options.show_titles)
        self._show_titles_check.toggled.connect(self._on_show_titles)

        self._width_spin = QSpinBox()
        self._width_spin.setRange(MIN_COLUMNS, MAX_COLUMNS)
        self._width_spin.setValue(options.columns)
        self._width_spin.valueChanged.connect(self._on_width)

        self._height_spin = QSpinBox()
        self._height_spin.setRange(MIN_ROWS, MAX_ROWS)
        self._height_spin.setValue(options.rows)
        self._height_spin.valueChanged.connect(self._on_height)

        self._background_type_combo = QComboBox()
        self._background_type_combo.addItem("color")
        self._background_type_combo.setCurrentText(options.background_type)
        self._background_type_combo.currentTextChanged.connect(
            self._on_background_type
        )

        self._background_color_button = QPushButton(options.background_color)
        self._background_color_button.clicked.connect(self._on_background_color)

        self._gap_spin = QSpinBox()
        self._gap_spin.setRange(MIN_GAP, MAX_GAP)
        self._gap_spin.setValue(options.gap)
        self._gap_spin.valueChanged.connect(self._on_gap)

        self._show_numbers_check = QCheckBox("Show numbers")
        self._show_numbers_check.setChecked(options.show_numbers)
        self._show_numbers_check.toggled.connect(self._on_show_numbers)

        form = QFormLayout(self)
        form.addRow("Title", self._title_edit)
        form.addRow("", self._show_titles_check)
        form.addRow("Width", self._width_spin)
        form.addRow("Height", self._height_spin)
        form.addRow("Background Type", self._background_type_combo)
        form.addRow("Background Color", self._background_color_button)
        form.addRow("Gap", self._gap_spin)
        form.addRow("", self._show_numbers_check)

    def sync_from_model(self) -> None:
        """Re-read the model's options into the controls without emitting."""
        options = self._tier_list.options
        blockers = [
            QSignalBlocker(control)
            for control in (
                self._title_edit,
                self._show_titles_check,
                self._width_spin,
                self._height_spin,
                self._background_type_combo,
                self._gap_spin,
                self._show_numbers_check,
            )
        ]
        self._title_edit.setText(options.title)
        self._show_titles_check.setChecked(options.show_titles)
        self._width_spin.setValue(options.columns)
        self._height_spin.setValue(options.rows)
        self._background_type_combo.setCurrentText(options.background_type)
        self._background_color_button.setText(options.background_color)
        self._gap_spin.setValue(options.gap)
        self._show_numbers_check.setChecked(options.show_numbers)
        del blockers

    def _on_title_changed(self) -> None:
        self._tier_list.options.title = self._title_edit.text().strip() or "Tier List"
        self.options_changed.emit()

    def _on_show_titles(self, checked: bool) -> None:
        self._tier_list.options.show_titles = checked
        self.options_changed.emit()

    def _on_width(self, value: int) -> None:
        self.size_changed.emit(value, self._tier_list.options.rows)

    def _on_height(self, value: int) -> None:
        self.size_changed.emit(self._tier_list.options.columns, value)

    def _on_background_type(self, text: str) -> None:
        self._tier_list.options.background_type = text
        self.options_changed.emit()

    def _on_background_color(self) -> None:
        current = QColor(self._tier_list.options.background_color)
        color = QColorDialog.getColor(current, self, "Choose background color")
        if color.isValid():
            self._tier_list.options.background_color = color.name()
            self._background_color_button.setText(color.name())
            self.options_changed.emit()

    def _on_gap(self, value: int) -> None:
        self._tier_list.options.gap = value
        self.options_changed.emit()

    def _on_show_numbers(self, checked: bool) -> None:
        self._tier_list.options.show_numbers = checked
        self.options_changed.emit()
