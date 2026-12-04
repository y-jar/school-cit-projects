"""Test doubles shared across the suite."""

from tierlist.models import MediaItem

UNAVAILABLE_MESSAGE = "Set FAKE_KEY in .env to search this category."


def make_sample_items() -> list[MediaItem]:
    """Build three sample items with no network image URLs."""
    return [
        MediaItem(
            id="cinemeta:1",
            provider="cinemeta",
            title="Sample Movie",
            year=2000,
            subtitle=None,
            image_url=None,
            page_url=None,
            media_type="movie",
        ),
        MediaItem(
            id="gamelegend:2",
            provider="gamelegend",
            title="Sample Game",
            year=2010,
            subtitle=None,
            image_url=None,
            page_url=None,
            media_type="game",
        ),
        MediaItem(
            id="musicbrainz:3",
            provider="musicbrainz",
            title="Sample Album",
            year=None,
            subtitle=None,
            image_url=None,
            page_url=None,
            media_type="album",
        ),
    ]


class FakeSearchService:
    """A search service stand-in returning canned items."""

    def __init__(
        self,
        items: list[MediaItem],
        unavailable_categories: frozenset[str] = frozenset(),
    ) -> None:
        """Store the canned items and the categories reported unavailable."""
        self._items = items
        self._unavailable = frozenset(unavailable_categories)

    def missing_credentials_message(self, category: str) -> str | None:
        """Return the fake missing-credential message for unavailable categories."""
        if category in self._unavailable:
            return UNAVAILABLE_MESSAGE
        return None

    def attribution_for(self, category: str) -> str:
        """Return a fake attribution line."""
        return "Fake attribution."

    def provider_attributions(self) -> dict[str, str]:
        """Return fake attributions keyed by provider name."""
        return {"cinemeta": "Fake attribution.", "gamelegend": "Fake attribution."}

    def search(
        self, category: str, query: str, page: int = 1
    ) -> list[MediaItem]:
        """Return the canned items."""
        return list(self._items)
