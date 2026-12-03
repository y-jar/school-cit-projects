"""Image downloading and local image resolution for cards and exports."""

from pathlib import Path

import httpx

from tierlist.models import MediaItem
from tierlist.providers.cache import DiskCache

TIMEOUT_SECONDS = 10.0
USER_AGENT = "tierlist-app/0.1 (CIT 244 final project)"


def fetch_image_bytes(url: str) -> bytes | None:
    """Download image bytes, returning None on any failure."""
    try:
        response = httpx.get(
            url,
            timeout=TIMEOUT_SECONDS,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
        return response.content
    except httpx.HTTPError:
        return None


def resolve_local_image(item: MediaItem | None, cache: DiskCache) -> str | None:
    """Return a local image path for an item, or None when unresolved."""
    if item is None or not item.image_url:
        return None
    if Path(item.image_url).is_file():
        return item.image_url
    cached = cache.get_image_path(item.image_url)
    if cached is not None:
        return str(cached)
    return None
