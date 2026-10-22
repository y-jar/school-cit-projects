"""devdesk quote of the day service.

Author: Park Jones
What: Fetches a short quote and author from dummyjson.com for the quote card.
How: Call ``fetch_quote`` from the controller on the quote refresh timer.
Failures raise ``ApiError`` so the card can show that the quote is offline.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from devdesk_api import ApiError, get_json
from devdesk_config import DEFAULT_HTTP_TIMEOUT_SECONDS

QUOTE_API_URL = "https://dummyjson.com/quotes/random"


@dataclass(frozen=True, slots=True)
class QuoteSnapshot:
    """One reading for the quote card."""

    text: str
    author: str
    source: str
    fetched_at: datetime


def fetch_quote(
    *,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> QuoteSnapshot:
    """Return a random quote."""
    try:
        data = get_json(QUOTE_API_URL, timeout=timeout, session=session)
    except ApiError as error:
        raise ApiError(
            f"Could not load a quote: {error}",
            status_code=error.status_code,
        ) from error

    text = str(data.get("quote") or "").strip()
    author = str(data.get("author") or "").strip()
    if not text:
        raise ApiError("The quote API returned an empty quote.")

    return QuoteSnapshot(
        text=text,
        author=author or "Unknown author",
        source="dummyjson.com",
        fetched_at=datetime.now(timezone.utc),
    )
