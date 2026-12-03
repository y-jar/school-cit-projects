"""GameLegend provider for the Games category.

GameLegend is a keyless game discovery API. Responses embed an
attribution object; their terms require crediting GameLegend.
"""

import httpx

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError, Throttle, leading_year
from tierlist.providers.cache import DiskCache

SEARCH_URL = "https://www.gamelegend.com/api/v1/games"
USER_AGENT = "tierlist-app/0.1 (CIT 244 final project)"
SEARCH_TTL_SECONDS = 24 * 60 * 60
REQUEST_INTERVAL = 0.7
TIMEOUT_SECONDS = 15.0
RESULTS_PER_PAGE = 24


class GameLegendProvider(MediaProvider):
    """Search games on GameLegend. No credentials required."""

    name = "gamelegend"
    categories = ["games"]
    attribution = "Game data from GameLegend."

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
        """Always report configured: GameLegend is keyless."""
        return True

    def missing_credentials_message(self) -> str:
        return ""

    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search games, serving from the cache when possible."""
        cache_key = f"gamelegend:search:{query.lower()}:{page}"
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
            "q": query,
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
            raise ProviderError(self.name, "The game catalog is unreachable right now.") from error
        except ValueError as error:
            raise ProviderError(
                self.name, "The game catalog returned unreadable data."
            ) from error
        games = payload.get("games", [])
        return [self._normalize(game) for game in games]

    def _normalize(self, game: dict) -> MediaItem:
        slug = game.get("slug", "")
        return MediaItem(
            id=f"gamelegend:{slug}",
            provider=self.name,
            title=str(game.get("title", "")),
            year=leading_year(game.get("releaseDate")),
            subtitle=None,
            image_url=game.get("coverImageUrl"),
            page_url=game.get("url"),
            media_type="game",
            raw=game,
        )
