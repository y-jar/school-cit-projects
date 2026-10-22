"""Tests for the network identity service.

Author: Park Jones
What: Verifies IP, location, and ISP parsing plus rejection responses and
missing addresses.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from typing import Callable

import pytest

from devdesk_api import ApiError
from devdesk_network import fetch_network
from tests.conftest import FakeResponse, FakeSession

NETWORK_PAYLOAD = {
    "ip": "74.139.132.7",
    "success": True,
    "city": "Cynthiana",
    "region": "Kentucky",
    "country": "United States",
    "connection": {"isp": "Charter Communications Inc"},
}


def test_parses_network_details(fake_session: Callable[..., FakeSession]) -> None:
    session = fake_session(FakeResponse(NETWORK_PAYLOAD))
    network = fetch_network(session=session)

    assert network.ip_address == "74.139.132.7"
    assert network.city == "Cynthiana"
    assert network.region == "Kentucky"
    assert network.country == "United States"
    assert network.isp == "Charter Communications Inc"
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
