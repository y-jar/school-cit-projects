"""Tests for the network identity service.

Author: Park Jones
What: Verifies IP, location, and ISP parsing plus rejection responses and
missing addresses.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.3

from __future__ import annotations

from typing import Callable

import pytest

from devdesk_api import ApiError
from devdesk_network import fetch_network
from tests.conftest import FakeResponse, FakeSession

NETWORK_PAYLOAD = {
    "ip": "203.0.113.42",
    "success": True,
    "city": "Sample City",
    "region": "Sample State",
    "country": "United States",
    "connection": {"isp": "Example ISP"},
}


def test_parses_network_details(fake_session: Callable[..., FakeSession]) -> None:
    session = fake_session(FakeResponse(NETWORK_PAYLOAD))
    network = fetch_network(session=session)

    assert network.ip_address == "203.0.113.42"
    assert network.city == "Sample City"
    assert network.region == "Sample State"
    assert network.country == "United States"
    assert network.isp == "Example ISP"
    assert network.source == "ipwho.is"


def test_rejection_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(
        FakeResponse({"success": False, "message": "Rate limited"})
    )
    with pytest.raises(ApiError) as caught:
        fetch_network(session=session)
    assert "Rate limited" in str(caught.value)


def test_missing_ip_raises_api_error(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({"success": True}))
    with pytest.raises(ApiError) as caught:
        fetch_network(session=session)
    assert "no IP address" in str(caught.value)
