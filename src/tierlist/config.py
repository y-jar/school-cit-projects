"""Application constants and environment loading."""

from dotenv import load_dotenv

APP_NAME = "Tier List"


def load_env() -> None:
    """Load a local ``.env`` file when present, without overriding real environment variables."""
    load_dotenv(override=False)
