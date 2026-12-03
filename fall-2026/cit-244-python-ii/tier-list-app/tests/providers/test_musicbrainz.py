"""Tests for the MusicBrainz provider against a recorded live response."""

import json
from pathlib import Path

import httpx
import pytest

from tierlist.providers.cache import DiskCache
from tierlist.providers.musicbrainz import MusicBrainzProvider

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
) -> MusicBrainzProvider:
    if payload is None:
        payload = load_fixture("musicbrainz_release_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    return MusicBrainzProvider(cache=cache, http=http)


def test_release_search_parses_recorded_response(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    items = provider.search("music", "kind of blue")
    assert len(items) == 3
    first = items[0]
    assert first.id == "musicbrainz:e32a3f0b-1c19-3170-bb1c-650893774744"
    assert first.title == "Kind of Blue"
    assert first.year == 1987
    assert first.subtitle == "Miles Davis"
    assert first.media_type == "album"
    assert (
        first.image_url
        == "https://coverartarchive.org/release/e32a3f0b-1c19-3170-bb1c-650893774744/front-250"
    )
    assert (
        first.page_url
        == "https://musicbrainz.org/release/e32a3f0b-1c19-3170-bb1c-650893774744"
    )


def test_request_shape_and_user_agent(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("music", "kind of blue")
    request = requests[0]
    assert request.url.path == "/ws/2/release"
    assert request.url.params["query"] == "kind of blue"
    assert request.url.params["fmt"] == "json"
    assert request.url.params["limit"] == "24"
    assert request.headers["User-Agent"].startswith("tierlist-app/")


def test_missing_date_yields_no_year_and_artist_falls_back(cache: DiskCache) -> None:
    payload = {
        "count": 1,
        "releases": [
            {
                "id": "mbid-1",
                "title": "Untitled Era",
                "artist-credit": [
                    {"artist": {"name": "Deep Artist"}},
                ],
            }
        ],
    }
    provider = make_provider(cache, [], payload=payload)
    items = provider.search("music", "untitled")
    first = items[0]
    assert first.year is None
    assert first.subtitle == "Deep Artist"


def test_second_search_served_from_cache(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("music", "kind of blue")
    provider.search("music", "kind of blue")
    assert len(requests) == 1


def test_public_search_is_always_configured(cache: DiskCache) -> None:
    provider = MusicBrainzProvider(cache=cache)
    assert provider.is_configured()


def test_http_error_becomes_provider_error(cache: DiskCache) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "busy"})

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    provider = MusicBrainzProvider(cache=cache, http=http)
    with pytest.raises(Exception, match="unreachable"):
        provider.search("music", "kind of blue")
