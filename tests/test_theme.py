"""Tests that the theme tokens match the design palette."""

from tierlist.ui import theme


def test_palette_tokens_match_design() -> None:
    """Every documented webjar palette token is locked to its hex value."""
    assert theme.BACKGROUND == "#1a1a1a"
    assert theme.SURFACE == "#242424"
    assert theme.SURFACE_HOVER == "#2a2a2a"
    assert theme.BORDER == "#333333"
    assert theme.TEXT == "#e0e0e0"
    assert theme.MUTED == "#888888"
    assert theme.FAINT == "#666666"
    assert theme.ACCENT == "#d79921"
