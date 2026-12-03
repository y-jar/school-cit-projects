"""Tests for the Internet Archive provider against a recorded live response."""

import json
from pathlib import Path

import httpx
import pytest

from tierlist.providers.cache import DiskCache
from tierlist.providers.internet_archive import InternetArchiveProvider

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture()
def cache(tmp_path: Path) -> DiskCache:
    return DiskCache(tmp_path / "cache")


def make_provider(cache: DiskCache, requests: list) -> InternetArchiveProvider:
    payload = load_fixture("internet_archive_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    return InternetArchiveProvider(cache=cache, http=http)


def test_books_search_parses_recorded_response(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    items = provider.search("books", "frankenstein")
    assert "mediatype:(texts)" in requests[0].url.params["q"]
    assert len(items) == 3
    first = items[0]
    assert first.id == "archive:outcastsnovelofm0000steg"
    assert first.title == "Outcasts : a novel of Mary Shelley"
    assert first.year == 2016
    assert first.media_type == "texts"
    assert first.image_url == "https://archive.org/services/img/outcastsnovelofm0000steg"
    assert first.page_url == "https://archive.org/details/outcastsnovelofm0000steg"


def test_archive_search_has_no_mediatype_filter(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("archive", "frankenstein")
    assert "mediatype" not in requests[0].url.params["q"]


def test_public_search_is_always_configured(cache: DiskCache) -> None:
    provider = InternetArchiveProvider(cache=cache)
    assert provider.is_configured()


def test_second_search_served_from_cache(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("books", "frankenstein")
    provider.search("books", "frankenstein")
    assert len(requests) == 1
