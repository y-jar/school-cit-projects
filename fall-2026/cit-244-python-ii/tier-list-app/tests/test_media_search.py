"""Tests for the category dispatch service."""

import pytest

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError
from tierlist.services.media_search import MediaSearchService


class FakeProvider(MediaProvider):
    """A configurable provider double."""

    name = "fake"
    categories = ["movies", "tv"]
    attribution = "Fake attribution."

    def __init__(self, configured: bool = True) -> None:
        self._configured = configured
        self.calls: list[tuple[str, str, int]] = []

    def is_configured(self) -> bool:
        return self._configured

    def missing_credentials_message(self) -> str:
        return "Set FAKE_TOKEN in .env to search."

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        self.calls.append((category, query, page))
        return [
            MediaItem(
                id=f"fake:{query}",
                provider="fake",
                title=query,
                year=None,
                subtitle=None,
                image_url=None,
                page_url=None,
                media_type="movie",
            )
        ]


class AlwaysAvailableProvider(FakeProvider):
    """A provider double that never needs credentials."""

    name = "always"
    categories = ["books", "archive"]

    def is_configured(self) -> bool:
        return True

    def missing_credentials_message(self) -> str:
        return ""


@pytest.fixture()
def registry() -> dict[str, MediaProvider]:
    return {"cinemeta": FakeProvider(), "internet_archive": AlwaysAvailableProvider()}


def make_item(**overrides) -> MediaItem:
    fields: dict = {
        "id": "fake:query",
        "provider": "fake",
        "title": "Query",
        "year": None,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
    }
    fields.update(overrides)
    return MediaItem(**fields)


def test_search_dispatches_to_the_category_provider(registry: dict) -> None:
    service = MediaSearchService(registry)
    items = service.search("movies", "matrix")
    assert len(items) == 1
    assert registry["cinemeta"].calls == [("movies", "matrix", 1)]


def test_search_strips_whitespace_and_rejects_blank(registry: dict) -> None:
    service = MediaSearchService(registry)
    assert service.search("movies", "   ") == []
    assert registry["cinemeta"].calls == []


def test_providerless_category_returns_empty(registry: dict) -> None:
    service = MediaSearchService(registry)
    assert service.search("custom", "anything") == []
    assert service.search("unknown", "anything") == []


def test_is_available_reflects_configuration(registry: dict) -> None:
    service = MediaSearchService(registry)
    assert service.is_available("movies") is True
    assert service.is_available("books") is True
    registry["cinemeta"]._configured = False
    assert service.is_available("movies") is False


def test_unconfigured_search_raises_with_message(registry: dict) -> None:
    registry["cinemeta"]._configured = False
    service = MediaSearchService(registry)
    with pytest.raises(ProviderError, match="FAKE_TOKEN"):
        service.search("movies", "matrix")


def test_missing_credentials_message_ready_returns_none(registry: dict) -> None:
    service = MediaSearchService(registry)
    assert service.missing_credentials_message("movies") is None
    registry["cinemeta"]._configured = False
    assert service.missing_credentials_message("movies") == "Set FAKE_TOKEN in .env to search."


def test_attribution_for_category(registry: dict) -> None:
    service = MediaSearchService(registry)
    assert service.attribution_for("movies") == "Fake attribution."
    assert service.attribution_for("custom") is None
