"""Internet Archive provider for the Books and Archive categories."""

import httpx

from tierlist.models import MediaItem
from tierlist.providers.base import MediaProvider, ProviderError, Throttle, leading_year
from tierlist.providers.cache import DiskCache

SEARCH_URL = "https://archive.org/advancedsearch.php"
PAGE_BASE_URL = "https://archive.org/details/"
IMAGE_BASE_URL = "https://archive.org/services/img/"
CATEGORY_MEDIATYPES = {"books": "texts"}
SEARCH_TTL_SECONDS = 24 * 60 * 60
REQUEST_INTERVAL = 0.25
TIMEOUT_SECONDS = 15.0
RESULTS_PER_PAGE = 24


class InternetArchiveProvider(MediaProvider):
    """Search the Internet Archive. Public search needs no credentials."""

    name = "internet_archive"
    categories = ["books", "archive"]
    attribution = "Results and images from the Internet Archive."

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
        """Search one category, serving from the cache when possible."""
        cache_key = f"archive:search:{category}:{query.lower()}:{page}"
        cached = self._cache.get_json(cache_key)
        if cached is not None:
            return [MediaItem(**entry) for entry in cached]
        items = self._fetch(category, query, page)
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

    def _fetch(self, category: str, query: str, page: int) -> list[MediaItem]:
        search_query = query
        mediatype = CATEGORY_MEDIATYPES.get(category)
        if mediatype is not None:
            search_query = f"{query} AND mediatype:({mediatype})"
        params = [
            ("q", search_query),
            ("fl[]", "identifier"),
            ("fl[]", "title"),
            ("fl[]", "year"),
            ("fl[]", "date"),
            ("fl[]", "mediatype"),
            ("rows", RESULTS_PER_PAGE),
            ("page", page),
            ("output", "json"),
        ]
        self._throttle.wait()
        try:
            response = self._http.get(SEARCH_URL, params=params)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as error:
            raise ProviderError(
                self.name, "The Internet Archive is unreachable right now."
            ) from error
        except ValueError as error:
            raise ProviderError(
                self.name, "The Internet Archive returned unreadable data."
            ) from error
        docs = payload.get("response", {}).get("docs", [])
        return [self._normalize(doc) for doc in docs]

    def _normalize(self, doc: dict) -> MediaItem:
        identifier = doc.get("identifier", "")
        title = doc.get("title")
        if isinstance(title, list):
            title = title[0] if title else ""
        year = doc.get("year")
        if year is None:
            year = leading_year(doc.get("date"))
        else:
            year = leading_year(str(year)) or leading_year(doc.get("date"))
        return MediaItem(
            id=f"archive:{identifier}",
            provider=self.name,
            title=str(title or ""),
            year=year,
            subtitle=None,
            image_url=f"{IMAGE_BASE_URL}{identifier}" if identifier else None,
            page_url=f"{PAGE_BASE_URL}{identifier}" if identifier else None,
            media_type=str(doc.get("mediatype", "archive")),
            raw=doc,
        )
