"""Tests for the disk cache: TTL payloads and image storage."""

from pathlib import Path

from tierlist.providers.cache import DiskCache


def test_json_roundtrip(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    cache.set_json("key", {"title": "The Matrix"}, ttl_seconds=60)
    assert cache.get_json("key") == {"title": "The Matrix"}


def test_expired_payload_returns_none(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    cache.set_json("key", "payload", ttl_seconds=-10)
    assert cache.get_json("key") is None


def test_corrupt_payload_returns_none(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    cache.set_json("key", "payload", ttl_seconds=60)
    for path in (tmp_path / "cache" / "responses").glob("*.json"):
        path.write_text("not json", encoding="utf-8")
    assert cache.get_json("key") is None


def test_missing_key_returns_none(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    assert cache.get_json("absent") is None


def test_image_roundtrip(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    stored = cache.set_image("https://example.com/pic.jpg", b"image-bytes", ".jpg")
    assert stored.is_file()
    found = cache.get_image_path("https://example.com/pic.jpg")
    assert found is not None
    assert found.read_bytes() == b"image-bytes"


def test_missing_image_returns_none(tmp_path: Path) -> None:
    cache = DiskCache(tmp_path / "cache")
    assert cache.get_image_path("https://example.com/absent.jpg") is None
