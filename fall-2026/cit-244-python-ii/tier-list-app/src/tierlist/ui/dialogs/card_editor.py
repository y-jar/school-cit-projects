"""Card editor dialog: description, title override, and year override."""

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
)

from tierlist.models import Card
from tierlist.ui import theme


class CardEditorDialog(QDialog):
    """Modal editor for one card's notes and metadata overrides."""

    def __init__(self, card: Card, parent=None) -> None:
        """Pre-fill the fields from the card's current values."""
        super().__init__(parent)
        self.setWindowTitle("Edit card")
        self.setMinimumWidth(380)
        self._card = card

        self._description_edit = QPlainTextEdit()
        self._description_edit.setPlaceholderText("Why does this belong here?")
        self._description_edit.setPlainText(card.description)

        self._title_edit = QLineEdit()
        self._title_edit.setPlaceholderText("Title")
        self._title_edit.setText(self._prefilled_title())

        self._year_edit = QLineEdit()
        self._year_edit.setPlaceholderText("Year")
        self._year_edit.setText(self._prefilled_year())

        self._error_label = QLabel()
        self._error_label.setObjectName("error")
        self._error_label.setStyleSheet(
            f"QLabel#error {{ color: {theme.ERROR}; border: none; background: transparent; }}"
        )
        self._error_label.setVisible(False)

        form = QFormLayout()
        form.addRow("Title", self._title_edit)
        form.addRow("Year", self._year_edit)
        form.addRow("Description", self._description_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self._error_label)
        layout.addWidget(buttons)

    def _prefilled_title(self) -> str:
        title = self._card.title_override or ""
        if not title and self._card.item is not None:
            title = self._card.item.title
        return title

    def _prefilled_year(self) -> str:
        year = self._card.display_year
        return "" if year is None else str(year)

    def year_is_valid(self) -> bool:
        """Report whether the year field is blank or a four-digit value."""
        text = self._year_edit.text().strip()
        return text == "" or (text.isdigit() and len(text) == 4)

    def accept(self) -> None:
        """Validate the year before closing; invalid input shows an inline message."""
        if not self.year_is_valid():
            self._error_label.setText("Year must be blank or four digits.")
            self._error_label.setVisible(True)
            return
        super().accept()

    def apply_to(self, card: Card) -> None:
        """Write the dialog values into the card."""
        card.description = self._description_edit.toPlainText().strip()
        card.title_override = self._title_edit.text().strip() or None
        year_text = self._year_edit.text().strip()
        card.year_override = int(year_text) if year_text else None
