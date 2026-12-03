"""Tests for the Cinemeta provider against a recorded live response."""

import json
from pathlib import Path

import httpx
import pytest

from tierlist.providers.cache import DiskCache
from tierlist.providers.cinemeta import CinemetaProvider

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
) -> CinemetaProvider:
    if payload is None:
        payload = load_fixture("cinemeta_movie_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=payload)

    http = httpx.Client(transport=httpx.MockTransport(handler), timeout=5)
    return CinemetaProvider(cache=cache, http=http)


def test_movie_search_parses_recorded_response(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    items = provider.search("movies", "matrix")
    assert len(items) == 20
    first = items[0]
    assert first.id == "cinemeta:tt0133093"
    assert first.title == "The Matrix"
    assert first.year == 1999
    assert first.media_type == "movie"
    assert first.image_url == "https://images.metahub.space/poster/small/tt0133093/img"
    assert first.page_url == "https://www.imdb.com/title/tt0133093/"


def test_request_url_encodes_the_query(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("movies", "the matrix")
    assert requests[0].url.path.endswith("/search=the matrix.json")
    assert requests[0].url.raw_path.endswith(b"/search=the%20matrix.json")
    assert requests[0].headers["User-Agent"].startswith("tierlist-app/")


def test_release_info_range_takes_the_start_year(cache: DiskCache) -> None:
    payload = {"metas": [{"id": "tt1", "name": "Anthology", "releaseInfo": "2008-2013"}]}
    provider = make_provider(cache, [], payload=payload)
    items = provider.search("movies", "anthology")
    assert items[0].year == 2008


def test_missing_poster_yields_no_image_url(cache: DiskCache) -> None:
    payload = {"metas": [{"id": "tt2", "name": "No Art"}]}
    provider = make_provider(cache, [], payload=payload)
    items = provider.search("movies", "no art")
    assert items[0].image_url is None


def test_second_search_served_from_cache(cache: DiskCache) -> None:
    requests: list = []
    provider = make_provider(cache, requests)
    provider.search("movies", "matrix")
    provider.search("movies", "matrix")
    assert len(requests) == 1


def test_public_catalog_is_always_configured(cache: DiskCache) -> None:
    provider = CinemetaProvider(cache=cache)
    assert provider.is_configured()
