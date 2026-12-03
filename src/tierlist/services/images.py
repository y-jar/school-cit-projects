"""Image downloading for thumbnails and card art."""

import httpx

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
