"""Tests for the GameLegend provider against a recorded live response."""

import json
from pathlib import Path

import httpx
import pytest

from tierlist.providers.cache import DiskCache
from tierlist.providers.gamelegend import GameLegendProvider

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture()
def cache(tmp_path: Path) -> DiskCache:
    return DiskCache(tmp_path / "cache")


def make_provider(
    cache: DiskCache,
    requests: list,
    payload: dict | None = None,
) -> GameLegendProvider:
    if payload is None:
        payload = load_fixture("gamelegend_game_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    return GameLegendProvider(cache=cache, http=http)


def test_game_search_parses_recorded_response(cache: DiskCache) -> None:
    provider = make_provider(cache, [])
    items = provider.search("games", "hollow knight")
    assert len(items) == 2
    first = items[0]
    assert first.id == "gamelegend:hollow-knight"
    assert first.title == "Hollow Knight"
    assert first.year == 2017
    assert first.media_type == "game"
    assert first.page_url == "https://www.gamelegend.com/games/hollow-knight"
    assert first.image_url is not None
    assert "steamstatic.com" in first.image_url


def test_request_shape_and_pagination(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("games", "hollow knight", page=2)
    assert requests[0].url.path == "/api/v1/games"
    assert requests[0].url.params["q"] == "hollow knight"
    assert requests[0].url.params["limit"] == "24"
    assert requests[0].url.params["offset"] == "24"
    assert requests[0].headers["User-Agent"].startswith("tierlist-app/")


def test_missing_cover_yields_no_image_url(cache: DiskCache) -> None:
    payload = {"games": [{"slug": "bare", "title": "Bare Game", "releaseDate": None}]}
    provider = make_provider(cache, [], payload=payload)
    items = provider.search("games", "bare")
    assert items[0].image_url is None
    assert items[0].year is None


def test_second_search_served_from_cache(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("games", "hollow knight")
    provider.search("games", "hollow knight")
    assert len(requests) == 1


def test_public_api_is_always_configured(cache: DiskCache) -> None:
    provider = GameLegendProvider(cache=cache)
    assert provider.is_configured()
