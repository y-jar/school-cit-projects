"""Tests for the card editor dialog: prefill, validation, and application."""

from PySide6.QtWidgets import QDialog

from tierlist.models import Card, MediaItem
from tierlist.ui.dialogs.card_editor import CardEditorDialog


def make_card(**overrides) -> Card:
    """Build a filled card, applying keyword overrides."""
    fields: dict = {
        "index": 0,
        "item": MediaItem(
            id="cinemeta:tt0133093",
            provider="cinemeta",
            title="The Matrix",
            year=1999,
            subtitle=None,
            image_url=None,
            page_url=None,
            media_type="movie",
        ),
        "description": "",
        "title_override": None,
        "year_override": None,
    }
    fields.update(overrides)
    return Card(**fields)


def test_prefills_from_metadata(qapp) -> None:
    dialog = CardEditorDialog(make_card())
    assert dialog._title_edit.text() == "The Matrix"
    assert dialog._year_edit.text() == "1999"


def test_prefills_empty_when_metadata_missing(qapp) -> None:
    card = make_card(
        item=MediaItem(
            id="manual:demo",
            provider="manual",
            title="",
            year=None,
            subtitle=None,
            image_url=None,
            page_url=None,
            media_type="image",
        )
    )
    dialog = CardEditorDialog(card)
    assert dialog._title_edit.text() == ""
    assert dialog._year_edit.text() == ""


def test_prefills_override_over_metadata(qapp) -> None:
    dialog = CardEditorDialog(make_card(title_override="My Label", year_override=2001))
    assert dialog._title_edit.text() == "My Label"
    assert dialog._year_edit.text() == "2001"


def test_invalid_year_blocks_accept(qapp) -> None:
    dialog = CardEditorDialog(make_card())
    dialog._year_edit.setText("12a")
    dialog.accept()
    assert dialog.result() != QDialog.DialogCode.Accepted
    assert not dialog.year_is_valid()


def test_short_year_blocks_accept(qapp) -> None:
    dialog = CardEditorDialog(make_card())
    dialog._year_edit.setText("99")
    dialog.accept()
    assert dialog.result() != QDialog.DialogCode.Accepted


def test_blank_year_is_valid(qapp) -> None:
    dialog = CardEditorDialog(make_card())
    dialog._year_edit.setText("")
    dialog.accept()
    assert dialog.result() == QDialog.DialogCode.Accepted


def test_apply_sets_overrides_and_strips_description(qapp) -> None:
    card = make_card()
    dialog = CardEditorDialog(card)
    dialog._description_edit.setPlainText("  keeps its place  ")
    dialog._title_edit.setText("Red Pill Cinema")
    dialog._year_edit.setText("1999")
    dialog.accept()
    dialog.apply_to(card)
    assert card.description == "keeps its place"
    assert card.title_override == "Red Pill Cinema"
    assert card.display_title == "Red Pill Cinema"
    assert card.year_override == 1999


def test_apply_blank_fields_fall_back_to_metadata(qapp) -> None:
    card = make_card()
    dialog = CardEditorDialog(card)
    dialog._title_edit.setText("")
    dialog._year_edit.setText("")
    dialog.accept()
    dialog.apply_to(card)
    assert card.title_override is None
    assert card.year_override is None
    assert card.display_title == "The Matrix"
    assert card.display_year == 1999


def test_apply_description_roundtrip(qapp) -> None:
    card = make_card(description="first note")
    dialog = CardEditorDialog(card)
    assert dialog._description_edit.toPlainText() == "first note"
    dialog._description_edit.setPlainText("second note")
    dialog.accept()
    dialog.apply_to(card)
    assert card.description == "second note"
