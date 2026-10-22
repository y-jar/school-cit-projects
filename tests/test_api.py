"""Tests for the shared HTTP helper.

Author: Park Jones
What: Verifies JSON decoding, headers, HTTP status errors, timeouts, and
malformed payload handling in ``devdesk_api``.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Callable

import pytest
import requests

from devdesk_api import USER_AGENT, ApiError, get_json, post_json
from tests.conftest import FakeResponse, FakeSession


def test_get_json_returns_object(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"ok": True}))
    data = get_json(
        "https://example.test/data",
        params={"zip": "90210"},
        session=session,
    )

    assert data == {"ok": True}
    method, url, kwargs = session.requests[0]
    assert method == "GET"
    assert url == "https://example.test/data"
    assert kwargs["params"] == {"zip": "90210"}
    assert kwargs["headers"]["User-Agent"] == USER_AGENT
    assert kwargs["timeout"] == 10


def test_post_json_sends_body_and_headers(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"choices": []}))
    data = post_json(
        "https://example.test/chat",
        {"model": "openai", "messages": []},
        headers={"Authorization": "Bearer token"},
        session=session,
    )

    assert data == {"choices": []}
    method, _, kwargs = session.requests[0]
    assert method == "POST"
    assert kwargs["json"]["model"] == "openai"
    assert kwargs["headers"]["Authorization"] == "Bearer token"
    assert kwargs["headers"]["Content-Type"] == "application/json"


def test_http_error_raises_api_error_with_status(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"error": "nope"}, status_code=404))
    with pytest.raises(ApiError) as caught:
        get_json("https://example.test/missing", session=session)
    assert caught.value.status_code == 404


def test_timeout_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(requests.Timeout("slow"))
    with pytest.raises(ApiError) as caught:
        get_json("https://example.test/slow", session=session)
    assert caught.value.status_code is None
    assert "timed out" in str(caught.value)


def test_invalid_json_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(
        FakeResponse(json_error=ValueError("not json")),
    )
    with pytest.raises(ApiError) as caught:
        get_json("https://example.test/bad", session=session)
    assert "invalid JSON" in str(caught.value)


def test_non_object_json_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse(["not", "an", "object"]))
    with pytest.raises(ApiError) as caught:
        get_json("https://example.test/list", session=session)
    assert "unexpected JSON shape" in str(caught.value)
