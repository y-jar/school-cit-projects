"""Application constants and platform paths."""

import os
from pathlib import Path

APP_NAME = "Tier List"

CACHE_DIR = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "tierlist"
DATA_DIR = (
    Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "tierlist"
)
ASSETS_DIR = DATA_DIR / "assets"
