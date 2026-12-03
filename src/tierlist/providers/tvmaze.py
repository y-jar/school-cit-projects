"""TVmaze provider for the TV category.

TVmaze offers an official, keyless REST API licensed CC BY-SA. Their
terms permit hotlinking the image CDN, which this app caches locally.
"""

import httpx

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError, Throttle, leading_year
from tierlist.providers.cache import DiskCache

SEARCH_URL = "https://api.tvmaze.com/search/shows"
USER_AGENT = "tierlist-app/0.1 (CIT 244 final project)"
SEARCH_TTL_SECONDS = 24 * 60 * 60
REQUEST_INTERVAL = 0.6
TIMEOUT_SECONDS = 15.0


class TvmazeProvider(MediaProvider):
    """Search TV shows on TVmaze. No credentials required."""

    name = "tvmaze"
    categories = ["tv"]
    attribution = "TV data from TVmaze."

    def __init__(
        self,
        cache: DiskCache,
        http: httpx.Client | None = None,
    ) -> None:
        """Store the cache and an injectable HTTP client."""
        self._cache = cache
        self._http = http or httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=True)
        self._throttle = Throttle(REQUEST_INTERVAL)

    def is_configured(self) -> bool:
        """Always report configured: the TVmaze public API is keyless."""
        return True

    def missing_credentials_message(self) -> str:
        return ""

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search shows, serving from the cache when possible."""
        cache_key = f"tvmaze:search:{query.lower()}:{page}"
        cached = self._cache.get_json(cache_key)
        if cached is not None:
            return [MediaItem(**entry) for entry in cached]
        items = self._fetch(query)
        self._cache.set_json(
            cache_key,
            [
                {
                    "id": item.id,
                    "provider": item.provider,
                    "title": item.title,
                    "year": item.year,
                    "subtitle": item.subtitle,
                    "image_url": item.image_url,
                    "page_url": item.page_url,
                    "media_type": item.media_type,
                }
                for item in items
            ],
            SEARCH_TTL_SECONDS,
        )
        return items

    def _fetch(self, query: str) -> list[MediaItem]:
        self._throttle.wait()
        try:
            response = self._http.get(
                SEARCH_URL,
                params={"q": query},
                headers={"User-Agent": USER_AGENT},
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as error:
            raise ProviderError(self.name, "TVmaze is unreachable right now.") from error
        except ValueError as error:
            raise ProviderError(self.name, "TVmaze returned unreadable data.") from error
        return [self._normalize(entry) for entry in payload]

    def _normalize(self, entry: dict) -> MediaItem:
        show = entry.get("show", {})
        show_id = show.get("id")
        image = show.get("image") or {}
        return MediaItem(
            id=f"tvmaze:{show_id}",
            provider=self.name,
            title=str(show.get("name", "")),
            year=leading_year(show.get("premiered")),
            subtitle=None,
            image_url=image.get("original") or image.get("medium"),
            page_url=show.get("url"),
            media_type="tv",
            raw=show,
        )
