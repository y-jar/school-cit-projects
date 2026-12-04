"""Category-to-provider dispatch for media search. The UI goes through this service."""

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError

CATEGORY_PROVIDER_NAMES = {
    "movies": "cinemeta",
    "tv": "tvmaze",
    "games": "gamelegend",
    "books": "internet_archive",
    "music": "musicbrainz",
    "archive": "internet_archive",
}


class MediaSearchService:
    """Dispatches category searches to the provider registry."""

    def __init__(self, providers: dict[str, MediaProvider]) -> None:
        """Store the provider registry keyed by provider name."""
        self._providers = providers

    def provider_for(self, category: str) -> MediaProvider | None:
        """Return the provider for a category, or None for providerless categories."""
        name = CATEGORY_PROVIDER_NAMES.get(category)
        if name is None:
            return None
        return self._providers.get(name)

    def is_available(self, category: str) -> bool:
        """Report whether the category has a configured provider."""
        provider = self.provider_for(category)
        return provider is not None and provider.is_configured()

    def missing_credentials_message(self, category: str) -> str | None:
        """Return the missing-credential message for a category, or None when ready."""
        provider = self.provider_for(category)
        if provider is None or provider.is_configured():
            return None
        return provider.missing_credentials_message()

    def attribution_for(self, category: str) -> str | None:
        """Return the attribution text required by the category's provider."""
        provider = self.provider_for(category)
        if provider is None:
            return None
        return provider.attribution

    def provider_attributions(self) -> dict[str, str]:
        """Return the attribution text for every registered provider."""
        return {
            name: provider.attribution
            for name, provider in self._providers.items()
        }

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search one category, raising ProviderError with a user-facing message."""
        text = query.strip()
        if not text:
            return []
        provider = self.provider_for(category)
        if provider is None:
            return []
        if not provider.is_configured():
            raise ProviderError(provider.name, provider.missing_credentials_message())
        return provider.search(category, text, page)
