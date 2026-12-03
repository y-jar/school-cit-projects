"""Tests for the search and image QRunnable workers."""

from pathlib import Path

from tierlist.providers.base import ProviderError
from tierlist.providers.cache import DiskCache
from tierlist.ui.workers import (
    ImageSignals,
    ImageWorker,
    SearchSignals,
    SearchWorker,
    extension_for_url,
)
from fakes import FakeSearchService, make_sample_items


def test_extension_for_url_common_cases() -> None:
    assert extension_for_url("https://x.test/a/b.jpg") == ".jpg"
    assert extension_for_url("https://x.test/a/b.PNG?q=100") == ".png"
    assert extension_for_url("https://x.test/a/b.webp") == ".webp"
    assert extension_for_url("https://x.test/a/noext") == ".jpg"


def test_search_worker_emits_finished(qapp) -> None:
    service = FakeSearchService(make_sample_items())
    signals = SearchSignals()
    received: list[list] = []
    signals.finished.connect(received.append)
    worker = SearchWorker(service, "movies", "matrix", 1, signals)
    worker.run()
    assert len(received) == 1
    assert [item.title for item in received[0]] == [
        "Sample Movie",
        "Sample Game",
        "Sample Album",
    ]


def test_search_worker_emits_provider_message(qapp) -> None:
    class FailingService(FakeSearchService):
        def search(self, category, query, page=1):
            raise ProviderError("fake", "The fake provider is unreachable.")

    service = FailingService(make_sample_items())
    signals = SearchSignals()
    failures: list[str] = []
    signals.failed.connect(failures.append)
    worker = SearchWorker(service, "movies", "matrix", 1, signals)
    worker.run()
    assert failures == ["The fake provider is unreachable."]


def test_search_worker_converts_unexpected_errors(qapp) -> None:
    class BrokenService(FakeSearchService):
        def search(self, category, query, page=1):
            raise RuntimeError("boom")

    service = BrokenService(make_sample_items())
    signals = SearchSignals()
    failures: list[str] = []
    signals.failed.connect(failures.append)
    worker = SearchWorker(service, "movies", "matrix", 1, signals)
    worker.run()
    assert failures and "failed" in failures[0]


def test_image_worker_resolves_cached_image(qapp, tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    stored = cache.set_image("https://x.test/pic.jpg", b"bytes", ".jpg")
    signals = ImageSignals()
    ready: list[tuple[str, str]] = []
    signals.ready.connect(lambda url, path: ready.append((url, path)))
    worker = ImageWorker("https://x.test/pic.jpg", cache, signals)
    worker.run()
    assert ready == [("https://x.test/pic.jpg", str(stored))]


def test_image_worker_downloads_and_caches(qapp, tmp_path: Path, monkeypatch) -> None:
    cache = DiskCache(tmp_path / "cache")
    monkeypatch.setattr(
        "tierlist.ui.workers.fetch_image_bytes", lambda url: b"downloaded"
    )
    signals = ImageSignals()
    ready: list[tuple[str, str]] = []
    signals.ready.connect(lambda url, path: ready.append((url, path)))
    worker = ImageWorker("https://x.test/new.jpg", cache, signals)
    worker.run()
    assert ready
    assert Path(ready[0][1]).read_bytes() == b"downloaded"


def test_image_worker_reports_failure(qapp, tmp_path: Path, monkeypatch) -> None:
    cache = DiskCache(tmp_path / "cache")
    monkeypatch.setattr("tierlist.ui.workers.fetch_image_bytes", lambda url: None)
    signals = ImageSignals()
    failures: list[str] = []
    signals.failed.connect(failures.append)
    worker = ImageWorker("https://x.test/broken.jpg", cache, signals)
    worker.run()
    assert failures == ["https://x.test/broken.jpg"]
