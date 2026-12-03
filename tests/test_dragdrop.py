"""Tests for the drag-and-drop MIME payload."""

from PySide6.QtCore import QByteArray, QMimeData

from tierlist.models import MediaItem
from tierlist.ui.dragdrop import MIME_TYPE, decode_item, make_mime_data


def make_item(**overrides) -> MediaItem:
    fields: dict = {
        "id": "cinemeta:tt0133093",
        "provider": "cinemeta",
        "title": "The Matrix",
        "year": 1999,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
        "raw": None,
    }
    fields.update(overrides)
    return MediaItem(**fields)


def test_roundtrip_preserves_all_fields(qapp) -> None:
    item = make_item(
        title="Café Dreams",
        subtitle="Artiste",
        year=None,
        image_url="/tmp/some local file.png",
        page_url="https://example.com/x?y=1",
    )
    decoded = decode_item(make_mime_data(item))
    assert decoded is not None
    for field in (
        "id",
        "provider",
        "title",
        "year",
        "subtitle",
        "image_url",
        "page_url",
        "media_type",
    ):
        assert getattr(decoded, field) == getattr(item, field)


def test_raw_payload_is_excluded(qapp) -> None:
    item = make_item(raw={"big": "provider blob"})
    decoded = decode_item(make_mime_data(item))
    assert decoded is not None
    assert decoded.raw is None


def test_decode_rejects_other_mime(qapp) -> None:
    plain = QMimeData()
    plain.setText("not a tier list payload")
    assert decode_item(plain) is None


def test_decode_rejects_corrupt_payload(qapp) -> None:
    broken = QMimeData()
    broken.setData(MIME_TYPE, QByteArray(b"{not json"))
    assert decode_item(broken) is None


def test_encoded_payload_is_json_of_known_fields(qapp) -> None:
    item = make_item()
    mime = make_mime_data(item)
    assert mime.hasFormat(MIME_TYPE)
    assert b"The Matrix" in bytes(mime.data(MIME_TYPE))
