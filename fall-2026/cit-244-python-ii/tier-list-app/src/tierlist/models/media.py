"""Media item model shared by providers, services, and the UI."""

from dataclasses import dataclass


@dataclass
class MediaItem:
    """One media entry returned by a provider or added through manual import."""

    id: str
    provider: str
    title: str
    year: int | None
    subtitle: str | None
    image_url: str | None
    page_url: str | None
    media_type: str
    raw: dict | None = None
