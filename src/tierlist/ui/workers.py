"""Worker threads for provider searches and image downloads.

Workers run on daemon ``threading.Thread`` instances and report through
Qt signals, which Qt queues back to the UI thread. QThreadPool was
rejected during M3 testing: pool-thread event posts are dropped in this
PySide6 6.12.1 environment, while plain Python threads deliver reliably.
"""

import threading
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import QObject, Signal

from tierlist.providers.base import ProviderError
from tierlist.providers.cache import DiskCache
from tierlist.services.export import ExportRequest, export_project
from tierlist.services.images import fetch_image_bytes
from tierlist.services.media_search import MediaSearchService

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def emit_safely(signal, *args) -> None:
    """Emit a signal, ignoring a receiver deleted at shutdown."""
    try:
        signal.emit(*args)
    except RuntimeError:
        return


def extension_for_url(url: str) -> str:
    """Return the image file extension for a URL, defaulting to .jpg."""
    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix if suffix in IMAGE_EXTENSIONS else ".jpg"


class SearchSignals(QObject):
    """Signals emitted when a search worker finishes."""

    finished = Signal(list)
    failed = Signal(str)


class SearchWorker:
    """Runs one provider search off the UI thread."""

    def __init__(
        self,
        service: MediaSearchService,
        category: str,
        query: str,
        page: int,
        signals: SearchSignals,
    ) -> None:
        """Store the search request and its signal emitter."""
        self._service = service
        self._category = category
        self._query = query
        self._page = page
        self._signals = signals

    def start(self) -> None:
        """Run the search on a daemon thread."""
        threading.Thread(target=self.run, daemon=True).start()

    def run(self) -> None:
        """Run the search and emit finished or failed."""
        try:
            items = self._service.search(self._category, self._query, self._page)
        except ProviderError as error:
            emit_safely(self._signals.failed, error.message)
            return
        except Exception:
            emit_safely(
                self._signals.failed,
                "The search failed. Check your connection and try again.",
            )
            return
        emit_safely(self._signals.finished, items)


class ImageSignals(QObject):
    """Signals emitted when an image download finishes."""

    ready = Signal(str, str)
    failed = Signal(str)


class ImageWorker:
    """Downloads one image into the cache, or resolves an already cached one."""

    def __init__(self, url: str, cache: DiskCache, signals: ImageSignals) -> None:
        """Store the image URL, the cache, and the signal emitter."""
        self._url = url
        self._cache = cache
        self._signals = signals

    def start(self) -> None:
        """Run the download on a daemon thread."""
        threading.Thread(target=self.run, daemon=True).start()

    def run(self) -> None:
        """Emit ready with a local path, or failed."""
        cached = self._cache.get_image_path(self._url)
        if cached is not None:
            emit_safely(self._signals.ready, self._url, str(cached))
            return
        data = fetch_image_bytes(self._url)
        if data is None:
            emit_safely(self._signals.failed, self._url)
            return
        path = self._cache.set_image(
            self._url, data, extension_for_url(self._url)
        )
        emit_safely(self._signals.ready, self._url, str(path))


class ExportSignals(QObject):
    """Signals emitted when an export finishes."""

    finished = Signal(object)


class ExportWorker:
    """Runs one export off the UI thread."""

    def __init__(
        self,
        format_name: str,
        request: "ExportRequest",
        signals: ExportSignals,
    ) -> None:
        """Store the export request and its signal emitter."""
        self._format_name = format_name
        self._request = request
        self._signals = signals

    def start(self) -> None:
        """Run the export on a daemon thread."""
        threading.Thread(target=self.run, daemon=True).start()

    def run(self) -> None:
        """Run the pipeline and emit the result."""
        result = export_project(self._request, self._format_name)
        emit_safely(self._signals.finished, result)

