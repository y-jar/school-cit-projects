"""devdesk shared HTTP helpers.

Author: Park Jones
What: Wraps GET and POST JSON requests with consistent headers, timeouts,
and one ``ApiError`` type so every service reports failures the same way.
How: Services call ``get_json`` or ``post_json`` and pass an optional
``requests.Session`` for tests. The view never calls this module directly.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

from typing import Any, Mapping

import requests

from devdesk_config import APP_NAME, APP_VERSION, DEFAULT_HTTP_TIMEOUT_SECONDS

USER_AGENT = f"{APP_NAME}/{APP_VERSION} (CIT 244 dashboard)"

QueryValue = str | int | float


class ApiError(Exception):
    """A network, HTTP, or payload problem that the view can display."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


def get_json(
    url: str,
    *,
    params: Mapping[str, QueryValue] | None = None,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """Fetch one JSON object and return it as a dictionary."""
    active_session, owns_session = _session_for(session)
    try:
        response = active_session.get(
            url,
            params=params,
            timeout=timeout,
            headers=_headers(),
        )
        return _decode(response)
    except ValueError as error:
        raise ApiError("The API returned invalid JSON.") from error
    except requests.RequestException as error:
        raise _request_error(error) from error
    finally:
        if owns_session:
            active_session.close()


def post_json(
    url: str,
    payload: Mapping[str, Any],
    *,
    headers: Mapping[str, str] | None = None,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """Send a JSON body and return the JSON object response."""
    active_session, owns_session = _session_for(session)
    request_headers = _headers()
    request_headers["Content-Type"] = "application/json"
    if headers:
        request_headers.update(headers)

    try:
        response = active_session.post(
            url,
            json=dict(payload),
            timeout=timeout,
            headers=request_headers,
        )
        return _decode(response)
    except ValueError as error:
        raise ApiError("The API returned invalid JSON.") from error
    except requests.RequestException as error:
        raise _request_error(error) from error
    finally:
        if owns_session:
            active_session.close()


def _session_for(
    session: requests.Session | None,
) -> tuple[requests.Session, bool]:
    if session is not None:
        return session, False
    return requests.Session(), True


def _headers() -> dict[str, str]:
    return {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }


def _decode(response: requests.Response) -> dict[str, Any]:
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise ApiError("The API returned an unexpected JSON shape.")
    return data


def _request_error(error: requests.RequestException) -> ApiError:
    status_code = getattr(error.response, "status_code", None)
    if status_code is not None:
        return ApiError(f"HTTP {status_code} from the API.", status_code)
    if isinstance(error, requests.Timeout):
        return ApiError("The API request timed out.")
    return ApiError(f"Could not reach the API: {error}")
