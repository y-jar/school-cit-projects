"""devdesk AI chat service.

Author: Park Jones
What: Sends a conversation to an OpenAI-compatible chat endpoint and returns
the assistant reply. Pollinations is the keyless default; environment
variables can point devdesk at another compatible provider.
How: Build ``ChatMessage`` entries, call ``fetch_reply``, and append the
returned message to the transcript in the view.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.2

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Sequence

import requests

from devdesk_api import ApiError, post_json
from devdesk_config import (
    AiConfig,
    DEFAULT_HTTP_TIMEOUT_SECONDS,
    ai_config_from_env,
)

CHAT_MAX_CHARS = 2000


@dataclass(frozen=True, slots=True)
class ChatMessage:
    """One turn in the chat transcript."""

    role: str
    content: str
    created_at: datetime


def fetch_reply(
    messages: Sequence[ChatMessage],
    *,
    config: AiConfig | None = None,
    timeout: int = DEFAULT_HTTP_TIMEOUT_SECONDS,
    session: requests.Session | None = None,
) -> ChatMessage:
    """Send the conversation and return one assistant message."""
    if not messages:
        raise ValueError("Enter a message before sending.")

    last_message = messages[-1]
    if last_message.role != "user":
        raise ValueError("The last message must come from the user.")

    prompt = last_message.content.strip()
    if not prompt:
        raise ValueError("Enter a message before sending.")
    if len(prompt) > CHAT_MAX_CHARS:
        raise ValueError(f"Messages are limited to {CHAT_MAX_CHARS} characters.")

    active_config = config or ai_config_from_env()
    headers = {"Content-Type": "application/json"}
    if active_config.api_key:
        headers["Authorization"] = f"Bearer {active_config.api_key}"

    payload = {
        "model": active_config.model,
        "messages": [
            {"role": message.role, "content": message.content}
            for message in messages[:-1]
        ]
        + [{"role": "user", "content": prompt}],
    }

    try:
        data = post_json(
            active_config.base_url,
            payload,
            headers=headers,
            timeout=timeout,
            session=session,
        )
    except ApiError as error:
        raise ApiError(
            f"The AI service is unavailable: {error}",
            status_code=error.status_code,
        ) from error

    choices = data.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ApiError("The AI service returned an unexpected response.")

    reply_message = choices[0].get("message")
    if not isinstance(reply_message, dict):
        raise ApiError("The AI service returned no assistant message.")

    reply_text = str(reply_message.get("content") or "").strip()
    if not reply_text:
        raise ApiError("The AI service returned an empty reply.")

    return ChatMessage(
        role="assistant",
        content=reply_text,
        created_at=datetime.now(timezone.utc),
    )
