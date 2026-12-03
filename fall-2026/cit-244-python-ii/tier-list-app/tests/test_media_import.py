"""Tests for manual media import."""

import os
from pathlib import Path

import pytest

from tierlist.services.media_import import (
    MAX_BYTES,
    SUPPORTED_EXTENSIONS,
    import_media_file,
)


def make_source(directory: Path, name: str = "cover.png", size: int = 64) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(b"\x89PNG-fake" + b"\0" * size)
    return path


def test_valid_image_is_copied_and_becomes_a_manual_item(tmp_path: Path) -> None:
    source = make_source(tmp_path / "src", "holiday snap.jpg")
    (tmp_path / "src" / "holiday snap.jpg").write_bytes(b"jpeg-bytes-here")
    result = import_media_file(source, tmp_path / "assets")
    assert result.ok
    assert result.item is not None
    item = result.item
    assert item.provider == "manual"
    assert item.title == "holiday snap"
    assert item.year is None
    assert item.media_type == "image"
    assert Path(item.image_url or "").is_file()
    assert Path(item.image_url or "").read_bytes() == b"jpeg-bytes-here"


def test_same_content_yields_stable_id(tmp_path: Path) -> None:
    first = make_source(tmp_path / "one", "a.png")
    second = make_source(tmp_path / "two", "b.png")
    result_a = import_media_file(first, tmp_path / "assets")
    result_b = import_media_file(second, tmp_path / "assets")
    assert result_a.ok and result_b.ok
    assert result_a.item is not None and result_b.item is not None
    assert result_a.item.id == result_b.item.id


def test_missing_file_fails(tmp_path: Path) -> None:
    result = import_media_file(tmp_path / "nope.png", tmp_path / "assets")
    assert not result.ok
    assert result.item is None


@pytest.mark.parametrize("name", ["notes.txt", "clip.mp4", "noext"])
def test_unsupported_extension_fails(tmp_path: Path, name: str) -> None:
    source = make_source(tmp_path, name)
    result = import_media_file(source, tmp_path / "assets")
    assert not result.ok


def test_supported_extensions_match_the_spec() -> None:
    assert SUPPORTED_EXTENSIONS == {".png", ".jpg", ".jpeg", ".webp", ".gif"}


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses file permissions")
def test_unreadable_file_fails(tmp_path: Path) -> None:
    source = make_source(tmp_path, "locked.png")
    source.chmod(0o000)
    result = import_media_file(source, tmp_path / "assets")
    assert not result.ok


def test_oversized_file_fails(tmp_path: Path) -> None:
    source = tmp_path / "big.png"
    source.write_bytes(b"\0" * (MAX_BYTES + 1))
    result = import_media_file(source, tmp_path / "assets")
    assert not result.ok
