"""Tests for the AI chat service.

Author: Park Jones
What: Verifies conversation payloads, assistant reply parsing, input limits,
provider overrides, and API failures.
How: Inject fake sessions from conftest and never call a live endpoint.

Run with: python3 -m pytest -v
"""

# version: 0.2

from __future__ import annotations

from datetime import datetime, timezone
from typing import Callable

import pytest

from devdesk_api import ApiError
from devdesk_chat import CHAT_MAX_CHARS, ChatMessage, fetch_reply
from devdesk_config import AiConfig
from tests.conftest import FakeResponse, FakeSession

REPLY_PAYLOAD = {
    "choices": [
        {
            "index": 0,
            "message": {"role": "assistant", "content": "devdesk ready"},
        }
    ]
}


def user_message(text: str) -> ChatMessage:
    return ChatMessage(
        role="user",
        content=text,
        created_at=datetime.now(timezone.utc),
    )


def test_sends_conversation_and_parses_reply(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse(REPLY_PAYLOAD))
    config = AiConfig(
        base_url="https://example.test/chat",
        api_key="secret",
        model="custom-model",
    )
    reply = fetch_reply([user_message("Hello")], config=config, session=session)

    assert reply.role == "assistant"
    assert reply.content == "devdesk ready"
    method, url, kwargs = session.requests[0]
    assert method == "POST"
    assert url == "https://example.test/chat"
    assert kwargs["json"]["model"] == "custom-model"
    assert kwargs["json"]["messages"] == [{"role": "user", "content": "Hello"}]
    assert kwargs["headers"]["Authorization"] == "Bearer secret"


def test_empty_message_is_rejected(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session()
    with pytest.raises(ValueError) as caught:
        fetch_reply([user_message("   ")], session=session)
    assert "Enter a message" in str(caught.value)
    assert session.requests == []


def test_long_message_is_rejected(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session()
    with pytest.raises(ValueError) as caught:
        fetch_reply([user_message("x" * (CHAT_MAX_CHARS + 1))], session=session)
    assert "limited" in str(caught.value)


def test_last_message_must_be_from_user(
    fake_session: Callable[..., FakeSession],
) -> None:
    assistant = ChatMessage(
        role="assistant",
        content="Hello",
        created_at=datetime.now(timezone.utc),
    )
    with pytest.raises(ValueError) as caught:
        fetch_reply([assistant], session=fake_session())
    assert "user" in str(caught.value)


def test_api_failure_is_wrapped(
    fake_session: Callable[..., FakeSession],
) -> None:
    session = fake_session(FakeResponse({}, status_code=502))
    with pytest.raises(ApiError) as caught:
        fetch_reply([user_message("Hello")], session=session)
    assert "AI service is unavailable" in str(caught.value)


def test_empty_reply_is_rejected(
    fake_session: Callable[..., FakeSession],
) -> None:
    payload = {"choices": [{"message": {"content": "   "}}]}
    session = fake_session(FakeResponse(payload))
    with pytest.raises(ApiError) as caught:
        fetch_reply([user_message("Hello")], session=session)
    assert "empty reply" in str(caught.value)
