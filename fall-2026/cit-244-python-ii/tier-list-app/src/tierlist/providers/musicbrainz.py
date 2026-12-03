"""MusicBrainz provider for the Music category, with cover art from the Cover Art Archive.

MusicBrainz public search needs no credentials. Their terms require a
meaningful User-Agent and an average of about one request per second.
"""

import httpx

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError, Throttle, leading_year
from tierlist.providers.cache import DiskCache

SEARCH_URL = "https://musicbrainz.org/ws/2/release"
PAGE_BASE_URL = "https://musicbrainz.org/release/"
COVER_BASE_URL = "https://coverartarchive.org/release/"
USER_AGENT = "tierlist-app/0.1 (CIT 244 final project)"
SEARCH_TTL_SECONDS = 24 * 60 * 60
REQUEST_INTERVAL = 1.1
TIMEOUT_SECONDS = 15.0
RESULTS_PER_PAGE = 24


class MusicBrainzProvider(MediaProvider):
    """Search album releases on MusicBrainz. No credentials required."""

    name = "musicbrainz"
    categories = ["music"]
    attribution = (
        "Music data from MusicBrainz. Cover art from the Cover Art Archive."
    )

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
        """Always report configured: the public search endpoint needs no key."""
        return True

    def missing_credentials_message(self) -> str:
        return ""

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search releases, serving from the cache when possible."""
        cache_key = f"musicbrainz:search:{query.lower()}:{page}"
        cached = self._cache.get_json(cache_key)
        if cached is not None:
            return [MediaItem(**entry) for entry in cached]
        items = self._fetch(query, page)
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

    def _fetch(self, query: str, page: int) -> list[MediaItem]:
        params = {
            "query": query,
            "fmt": "json",
            "limit": RESULTS_PER_PAGE,
            "offset": (page - 1) * RESULTS_PER_PAGE,
        }
        self._throttle.wait()
        try:
            response = self._http.get(
                SEARCH_URL, params=params, headers={"User-Agent": USER_AGENT}
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as error:
            raise ProviderError(self.name, "MusicBrainz is unreachable right now.") from error
        except ValueError as error:
            raise ProviderError(
                self.name, "MusicBrainz returned unreadable data."
            ) from error
        releases = payload.get("releases", [])
        return [self._normalize(release) for release in releases]

    def _normalize(self, release: dict) -> MediaItem:
        release_id = release.get("id", "")
        return MediaItem(
            id=f"musicbrainz:{release_id}",
            provider=self.name,
            title=str(release.get("title", "")),
            year=leading_year(release.get("date")),
            subtitle=self._artist_names(release.get("artist-credit", [])) or None,
            image_url=f"{COVER_BASE_URL}{release_id}/front-250" if release_id else None,
            page_url=f"{PAGE_BASE_URL}{release_id}" if release_id else None,
            media_type="album",
            raw=release,
        )

    def _artist_names(self, artist_credit: list) -> str:
        names: list[str] = []
        for entry in artist_credit:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name") or (entry.get("artist") or {}).get("name", "")
            if name:
                names.append(str(name))
        return ", ".join(names)
