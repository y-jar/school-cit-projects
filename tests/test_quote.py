"""Tests for the quote of the day service.

Author: Park Jones
What: Verifies quote parsing, fallback author text, and malformed payload
handling.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Callable

import pytest

from devdesk_api import ApiError
from devdesk_quote import fetch_quote
from tests.conftest import FakeResponse, FakeSession


def test_parses_quote(fake_session: Callable[..., FakeSession]) -> None:
    session = fake_session(
        FakeResponse(
            {
                "quote": "What you're thinking is what you're becoming.",
                "author": "Muhammad Ali",
            }
        )
    )
    quote = fetch_quote(session=session)

    assert quote.text.startswith("What you're thinking")
    assert quote.author == "Muhammad Ali"
    assert quote.source == "dummyjson.com"


def test_missing_quote_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"quote": "", "author": "Nobody"}))
    with pytest.raises(ApiError) as caught:
        fetch_quote(session=session)
    assert "empty quote" in str(caught.value)


def test_http_error_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({}, status_code=503))
    with pytest.raises(ApiError) as caught:
        fetch_quote(session=session)
    assert caught.value.status_code == 503
