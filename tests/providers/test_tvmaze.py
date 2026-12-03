"""Tests for the TVmaze provider against a recorded live response."""

import json
from pathlib import Path

import httpx
import pytest

from tierlist.providers.cache import DiskCache
from tierlist.providers.tvmaze import TvmazeProvider

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict | list:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture()
def cache(tmp_path: Path) -> DiskCache:
    return DiskCache(tmp_path / "cache")


def make_provider(
    cache: DiskCache,
    requests: list,
    payload: list | None = None,
) -> TvmazeProvider:
    if payload is None:
        payload = load_fixture("tvmaze_show_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    return TvmazeProvider(cache=cache, http=http)


def test_show_search_parses_recorded_response(cache: DiskCache) -> None:
    provider = make_provider(cache, [])
    items = provider.search("tv", "breaking bad")
    assert len(items) == 8
    first = items[0]
    assert first.title == "Breaking Bad"
    assert first.year == 2008
    assert first.media_type == "tv"
    assert first.id == "tvmaze:169"
    assert first.page_url == "https://www.tvmaze.com/shows/169/breaking-bad"
    assert first.image_url == "https://static.tvmaze.com/uploads/images/original_untouched/501/1253519.jpg"


def test_request_uses_the_search_endpoint(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("tv", "breaking bad")
    assert requests[0].url.path == "/search/shows"
    assert requests[0].url.params["q"] == "breaking bad"
    assert requests[0].headers["User-Agent"].startswith("tierlist-app/")


def test_show_without_image_yields_no_image_url(cache: DiskCache) -> None:
    payload = [
        {"score": 1.0, "show": {"id": 7, "name": "Bare Show", "premiered": None, "image": None}}
    ]
    provider = make_provider(cache, [], payload=payload)
    items = provider.search("tv", "bare show")
    assert items[0].image_url is None
    assert items[0].year is None


def test_second_search_served_from_cache(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("tv", "breaking bad")
    provider.search("tv", "breaking bad")
    assert len(requests) == 1


def test_public_api_is_always_configured(cache: DiskCache) -> None:
    provider = TvmazeProvider(cache=cache)
    assert provider.is_configured()
