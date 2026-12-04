"""Tests for filename template expansion, collisions, and previews."""

from datetime import datetime
from pathlib import Path

import pytest

from tierlist.services.filenames import (
    CollisionLimitReachedError,
    expand_template,
    preview_names,
    resolve_output_path,
)

WHEN = datetime(2026, 12, 4, 14, 15, 16)


def test_tokens_expand() -> None:
    assert expand_template("list_{date}_{time}", WHEN) == "list_2026-12-04_141516"


def test_spacer_token_expands_to_underscore() -> None:
    assert expand_template("a{spacer}b", WHEN) == "a_b"


def test_unknown_tokens_stay_as_written() -> None:
    assert expand_template("list_{unknown}", WHEN) == "list_{unknown}"


def test_empty_template_uses_default() -> None:
    assert expand_template("   ", WHEN) == "tierlist"


def test_first_free_path_is_the_base(tmp_path: Path) -> None:
    path = resolve_output_path("list_{date}", tmp_path, WHEN)
    assert path == tmp_path / "list_2026-12-04"


def test_existing_file_gets_a_suffix(tmp_path: Path) -> None:
    (tmp_path / "list_2026-12-04").touch()
    path = resolve_output_path("list_{date}", tmp_path, WHEN)
    assert path == tmp_path / "list_2026-12-04_1"


def test_suffixes_walk_until_free(tmp_path: Path) -> None:
    (tmp_path / "list_2026-12-04").touch()
    (tmp_path / "list_2026-12-04_1").touch()
    path = resolve_output_path("list_{date}", tmp_path, WHEN)
    assert path == tmp_path / "list_2026-12-04_2"


def test_collision_cap_raises(tmp_path: Path) -> None:
    (tmp_path / "list").touch()
    for counter in range(1, 101):
        (tmp_path / f"list_{counter}").touch()
    with pytest.raises(CollisionLimitReachedError):
        resolve_output_path("list", tmp_path, WHEN)


def test_suffix_is_kept_through_collisions(tmp_path: Path) -> None:
    (tmp_path / "list_2026-12-04.pdf").touch()
    path = resolve_output_path("list_{date}", tmp_path, WHEN, suffix=".pdf")
    assert path == tmp_path / "list_2026-12-04_1.pdf"


def test_preview_shows_first_names() -> None:
    assert preview_names("list_{date}", count=3, when=WHEN) == [
        "list_2026-12-04",
        "list_2026-12-04_1",
        "list_2026-12-04_2",
    ]


def test_preview_of_one_is_the_base() -> None:
    assert preview_names("list", count=1, when=WHEN) == ["list"]
