"""Tests for the drag-and-drop MIME payload."""

from PySide6.QtCore import QByteArray, QMimeData, QPoint, QPointF
from PySide6.QtWidgets import QApplication

from tierlist.models import MediaItem
from tierlist.ui.dragdrop import (
    MIME_TYPE,
    decode_payload,
    encode_payload,
    make_mime_data,
    should_start_drag,
)


class FakeMoveEvent:
    """A minimal mouse move event for threshold tests."""

    def __init__(self, x: float, y: float) -> None:
        """Store the event position."""
        self._position = QPointF(x, y)

    def position(self) -> QPointF:
        """Return the event position."""
        return self._position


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
    decoded = decode_payload(make_mime_data(item))
    assert decoded is not None
    assert decoded.source_index is None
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
        assert getattr(decoded.item, field) == getattr(item, field)


def test_source_index_roundtrip(qapp) -> None:
    item = make_item()
    decoded = decode_payload(make_mime_data(item, source_index=5))
    assert decoded is not None
    assert decoded.item.id == item.id
    assert decoded.source_index == 5


def test_raw_payload_is_excluded(qapp) -> None:
    item = make_item(raw={"big": "provider blob"})
    decoded = decode_payload(make_mime_data(item))
    assert decoded is not None
    assert decoded.item.raw is None


def test_decode_rejects_other_mime(qapp) -> None:
    plain = QMimeData()
    plain.setText("not a tier list payload")
    assert decode_payload(plain) is None


def test_decode_rejects_corrupt_payload(qapp) -> None:
    broken = QMimeData()
    broken.setData(MIME_TYPE, QByteArray(b"{not json"))
    assert decode_payload(broken) is None


def test_encoded_payload_is_json_of_known_fields(qapp) -> None:
    data = bytes(encode_payload(make_item(), source_index=2))
    assert b"The Matrix" in data
    assert b"source_index" in data


def test_should_start_drag_threshold(qapp) -> None:
    threshold = QApplication.startDragDistance()
    below = FakeMoveEvent(max(threshold - 5, 0), 0)
    above = FakeMoveEvent(threshold + 20, 0)
    assert should_start_drag(None, above) is False
    assert should_start_drag(QPoint(0, 0), below) is False
    assert should_start_drag(QPoint(0, 0), above) is True
