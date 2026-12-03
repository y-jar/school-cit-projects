"""Custom MIME payload for dragging media between widgets.

The payload is JSON and deliberately excludes ``MediaItem.raw``: it stays
small for in-process drags, and cards do not need the provider payload.
Card-to-card drags carry the source card index so a drop can move or swap
instead of placing carried content.
"""

import json
from dataclasses import dataclass

from PySide6.QtCore import QByteArray, QPoint, Qt
from PySide6.QtGui import QDrag, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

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


@dataclass
class DragPayload:
    """A decoded drag: the item and, for card drags, the source index."""

    item: MediaItem
    source_index: int | None = None


def encode_payload(item: MediaItem, source_index: int | None = None) -> QByteArray:
    """Encode a drag payload as JSON bytes for the custom MIME type."""
    data = {field: getattr(item, field) for field in PAYLOAD_FIELDS}
    data["source_index"] = source_index
    return QByteArray(json.dumps(data).encode("utf-8"))


def make_mime_data(item: MediaItem, source_index: int | None = None):
    """Build MIME data carrying the item's payload."""
    from PySide6.QtCore import QMimeData

    mime = QMimeData()
    mime.setData(MIME_TYPE, encode_payload(item, source_index))
    return mime


def decode_payload(mime) -> DragPayload | None:
    """Decode custom MIME data into a payload, or None when unreadable."""
    if not mime.hasFormat(MIME_TYPE):
        return None
    try:
        data = json.loads(bytes(mime.data(MIME_TYPE)).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    source_index = data.get("source_index")
    item = MediaItem(
        id=str(data.get("id", "")),
        provider=str(data.get("provider", "")),
        title=str(data.get("title", "")),
        year=data.get("year") if isinstance(data.get("year"), int) else None,
        subtitle=data.get("subtitle"),
        image_url=data.get("image_url"),
        page_url=data.get("page_url"),
        media_type=str(data.get("media_type", "")),
        raw=None,
    )
    return DragPayload(
        item=item,
        source_index=source_index if isinstance(source_index, int) else None,
    )


def should_start_drag(press_pos: QPoint | None, event) -> bool:
    """Report whether a mouse move exceeds the drag start threshold."""
    if press_pos is None:
        return False
    moved = event.position().toPoint() - press_pos
    return moved.manhattanLength() >= QApplication.startDragDistance()


def run_drag(
    source: QWidget,
    item: MediaItem,
    pixmap: QPixmap | None,
    source_index: int | None = None,
) -> None:
    """Start a drag carrying the payload and a thumbnail cursor."""
    drag = QDrag(source)
    drag.setMimeData(make_mime_data(item, source_index))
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
