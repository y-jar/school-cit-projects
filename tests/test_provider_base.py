"""Tests for shared provider parsing helpers."""

from tierlist.providers.base import leading_year


def test_leading_year_extracts_first_four_digits() -> None:
    assert leading_year("1999-03-30") == 1999
    assert leading_year("2008-2013") == 2008
    assert leading_year("1959") == 1959
    assert leading_year("released 2001") == 2001
    assert leading_year("24 Feb, 2017") == 2017


def test_leading_year_returns_none_without_a_year() -> None:
    assert leading_year("") is None
    assert leading_year(None) is None
    assert leading_year("no year here") is None
    assert leading_year("12") is None
