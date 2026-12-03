"""Shared provider interface, errors, throttling, and year parsing."""

import re
import threading
import time
from abc import ABC, abstractmethod
from typing import ClassVar

from tierlist.models import MediaItem

YEAR_PATTERN = re.compile(r"\d{4}")


class ProviderError(Exception):
    """A provider failure carrying a user-facing message."""

    def __init__(self, provider: str, message: str) -> None:
        """Store the provider name and the user-facing message."""
        super().__init__(message)
        self.provider = provider
        self.message = message


def leading_year(text: str | None) -> int | None:
    """Extract the first four-digit year from a date string, or None."""
    if not text:
        return None
    match = YEAR_PATTERN.search(str(text))
    return int(match.group()) if match else None


class Throttle:
    """A thread-safe minimum interval between requests."""

    def __init__(self, min_interval: float) -> None:
        """Store the interval and create the lock."""
        self._min_interval = min_interval
        self._lock = threading.Lock()
        self._last = 0.0

    def wait(self) -> None:
        """Sleep until the minimum interval since the last call has passed."""
        with self._lock:
            delay = self._min_interval - (time.monotonic() - self._last)
            if delay > 0:
                time.sleep(delay)
            self._last = time.monotonic()


class MediaProvider(ABC):
    """The base class every provider client implements."""

    name: ClassVar[str]
    categories: ClassVar[list[str]]
    attribution: ClassVar[str]

    @abstractmethod
    def is_configured(self) -> bool:
        """Report whether the required credentials are present."""

    @abstractmethod
    def missing_credentials_message(self) -> str:
        """Explain which environment variables are missing."""

    @abstractmethod
    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]:
        """Search one category and return normalized media items."""

    def supports(self, category: str) -> bool:
        """Report whether this provider handles a category."""
        return category in self.categories
