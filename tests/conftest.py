"""Shared pytest fixtures for devdesk service tests.

Author: Park Jones
What: Provides fake HTTP responses and sessions so every service test runs
without touching the network.
How: Request the ``fake_session`` fixture, pass it responses, then inject
the session into the service call under test.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Any, Callable, Iterable

import pytest
import requests


class FakeResponse:
    """A minimal requests.Response stand-in."""

    def __init__(
        self,
        payload: Any = None,
        *,
        status_code: int = 200,
        json_error: Exception | None = None,
    ) -> None:
        self.payload = payload
        self.status_code = status_code
        self.json_error = json_error

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"HTTP {self.status_code}",
                response=self,
            )

    def json(self) -> Any:
        if self.json_error is not None:
            raise self.json_error
        return self.payload


class FakeSession:
    """A requests.Session stand-in that returns queued responses."""

    def __init__(self, responses: Iterable[Any]) -> None:
        self._responses = list(responses)
        self.requests: list[tuple[str, str, dict[str, Any]]] = []

    def get(self, url: str, **kwargs: Any) -> FakeResponse:
        return self._next_response("GET", url, kwargs)

    def post(self, url: str, **kwargs: Any) -> FakeResponse:
        return self._next_response("POST", url, kwargs)

    def _next_response(
        self,
        method: str,
        url: str,
        kwargs: dict[str, Any],
    ) -> FakeResponse:
        self.requests.append((method, url, kwargs))
        if not self._responses:
            raise AssertionError("No fake response was queued for this request.")
        response = self._responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture
def fake_session() -> Callable[..., FakeSession]:
    """Return a factory that builds a FakeSession from queued responses."""

    def build(*responses: Any) -> FakeSession:
        return FakeSession(responses)

    return build
