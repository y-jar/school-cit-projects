"""Disk cache with TTLs for provider search payloads and images."""

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class DiskCache:
    """A TTL file cache storing JSON payloads and image bytes on disk."""

    def __init__(self, root: Path) -> None:
        """Create the cache directory layout under the given root."""
        self._root = Path(root)
        self._responses = self._root / "responses"
        self._images = self._root / "images"
        self._responses.mkdir(parents=True, exist_ok=True)
        self._images.mkdir(parents=True, exist_ok=True)

    def _response_path(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self._responses / f"{digest}.json"

    def get_json(self, key: str) -> Any | None:
        """Return a cached JSON payload that has not expired, or None."""
        path = self._response_path(key)
        if not path.is_file():
            return None
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if float(envelope.get("expires_at", 0)) < time.time():
            return None
        return envelope.get("payload")

    def set_json(self, key: str, payload: Any, ttl_seconds: int) -> None:
        """Store a JSON payload with an expiry timestamp."""
        envelope = {"expires_at": time.time() + ttl_seconds, "payload": payload}
        self._response_path(key).write_text(
            json.dumps(envelope), encoding="utf-8"
        )

    def image_path(self, key: str, extension: str) -> Path:
        """Return the storage path for an image key and extension."""
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self._images / f"{digest}{extension}"

    def get_image_path(self, key: str) -> Path | None:
        """Return the cached image path for a key, or None when absent."""
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        for path in self._images.glob(f"{digest}.*"):
            return path
        return None

    def set_image(self, key: str, data: bytes, extension: str) -> Path:
        """Write image bytes under the key and return the stored path."""
        path = self.image_path(key, extension)
        path.write_bytes(data)
        return path
