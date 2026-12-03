"""devdesk network identity service.

Author: Park Jones
What: Fetches the public IP address, approximate location, and internet
provider from ipwho.is for the network card.
How: Call ``fetch_network`` from the controller on the network refresh timer.
Failures raise ``ApiError`` and leave the previous card value in place.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from devdesk_api import ApiError, get_json
from devdesk_config import DEFAULT_HTTP_TIMEOUT_SECONDS

NETWORK_API_URL = "https://ipwho.is/"


@dataclass(frozen=True, slots=True)
class NetworkSnapshot:
    """One reading for the network card."""

    ip_address: str
    city: str
    region: str
    country: str
    isp: str
    source: str
    fetched_at: datetime


def fetch_network(
    *,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> NetworkSnapshot:
    """Return public network identity details."""
    try:
        data = get_json(NETWORK_API_URL, timeout=timeout, session=session)
    except ApiError as error:
        raise ApiError(
            f"Could not load network details: {error}",
            status_code=error.status_code,
        ) from error

    if data.get("success") is not True:
        message = str(data.get("message") or "The network API rejected the request.")
        raise ApiError(message)

    ip_address = str(data.get("ip") or "").strip()
    if not ip_address:
        raise ApiError("The network API returned no IP address.")

    connection = data.get("connection")
    isp = "Unknown provider"
    if isinstance(connection, dict) and connection.get("isp"):
        isp = str(connection["isp"])

    return NetworkSnapshot(
        ip_address=ip_address,
        city=str(data.get("city") or "Unknown city"),
        region=str(data.get("region") or "Unknown region"),
        country=str(data.get("country") or "Unknown country"),
        isp=isp,
        source="ipwho.is",
        fetched_at=datetime.now(timezone.utc),
    )
