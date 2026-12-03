"""Cinemeta provider for the Movies category.

Cinemeta is the public Stremio metadata add-on: keyless movie catalogues
with poster artwork served by MetaHub. It is community infrastructure
without an SLA, so failures degrade to a clear message.
"""

import httpx
from urllib.parse import quote

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError, Throttle, leading_year
from tierlist.providers.cache import DiskCache

SEARCH_URL = "https://v3-cinemeta.strem.io/catalog/movie/top/search="
PAGE_BASE_URL = "https://www.imdb.com/title/"
USER_AGENT = "tierlist-app/0.1 (CIT 244 final project)"
SEARCH_TTL_SECONDS = 24 * 60 * 60
REQUEST_INTERVAL = 0.5
TIMEOUT_SECONDS = 15.0


class CinemetaProvider(MediaProvider):
    """Search movies on the public Cinemeta catalog. No credentials required."""

    name = "cinemeta"
    categories = ["movies"]
    attribution = "Movie metadata from Cinemeta; posters from MetaHub."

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
        """Always report configured: Cinemeta is keyless."""
        return True

    def missing_credentials_message(self) -> str:
        return ""

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search movies, serving from the cache when possible."""
        cache_key = f"cinemeta:search:{query.lower()}:{page}"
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
        url = f"{SEARCH_URL}{quote(query)}.json"
        self._throttle.wait()
        try:
            response = self._http.get(url, headers={"User-Agent": USER_AGENT})
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as error:
            raise ProviderError(self.name, "The movie catalog is unreachable right now.") from error
        except ValueError as error:
            raise ProviderError(
                self.name, "The movie catalog returned unreadable data."
            ) from error
        metas = payload.get("metas", [])
        return [self._normalize(meta) for meta in metas]

    def _normalize(self, meta: dict) -> MediaItem:
        imdb_id = meta.get("imdb_id") or meta.get("id") or ""
        return MediaItem(
            id=f"cinemeta:{imdb_id}",
            provider=self.name,
            title=str(meta.get("name", "")),
            year=leading_year(meta.get("releaseInfo")),
            subtitle=None,
            image_url=meta.get("poster"),
            page_url=f"{PAGE_BASE_URL}{imdb_id}/" if imdb_id else None,
            media_type="movie",
            raw=meta,
        )
