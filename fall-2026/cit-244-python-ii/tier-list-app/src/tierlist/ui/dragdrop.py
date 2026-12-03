"""Custom MIME payload for dragging media between widgets.

The payload is JSON and deliberately excludes ``MediaItem.raw``: it stays
small for in-process drags, and cards do not need the provider payload.
"""

import json

from PySide6.QtCore import QByteArray, QPoint, Qt
from PySide6.QtGui import QDrag, QPixmap
from PySide6.QtWidgets import QWidget

from tierlist.models import MediaItem

MIME_TYPE = "application/x-tierlist-media"
PAYLOAD_FIELDS = (
    "id",
    "provider",
    "title",
    "year",
    "subtitle",
    "image_url",
    "page_url",
    "media_type",
)


def encode_item(item: MediaItem) -> QByteArray:
    """Encode a media item's fields as JSON bytes for the custom MIME type."""
    payload = {field: getattr(item, field) for field in PAYLOAD_FIELDS}
    return QByteArray(json.dumps(payload).encode("utf-8"))


def make_mime_data(item: MediaItem):
    """Build MIME data carrying the item's payload."""
    from PySide6.QtCore import QMimeData

    mime = QMimeData()
    mime.setData(MIME_TYPE, encode_item(item))
    return mime


def decode_item(mime) -> MediaItem | None:
    """Decode custom MIME data back into a media item, or None."""
    if not mime.hasFormat(MIME_TYPE):
        return None
    try:
        payload = json.loads(bytes(mime.data(MIME_TYPE)).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    return MediaItem(
        id=str(payload.get("id", "")),
        provider=str(payload.get("provider", "")),
        title=str(payload.get("title", "")),
        year=payload.get("year"),
        subtitle=payload.get("subtitle"),
        image_url=payload.get("image_url"),
        page_url=payload.get("page_url"),
        media_type=str(payload.get("media_type", "")),
        raw=None,
    )


def run_drag(source: QWidget, item: MediaItem, pixmap: QPixmap | None) -> None:
    """Start a drag carrying the item's payload and a thumbnail cursor."""
    drag = QDrag(source)
    drag.setMimeData(make_mime_data(item))
    if pixmap is not None and not pixmap.isNull():
        scaled = pixmap.scaled(
            64,
            64,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        drag.setPixmap(scaled)
        drag.setHotSpot(QPoint(scaled.width() // 2, scaled.height() // 2))
    drag.exec(Qt.DropAction.CopyAction)
