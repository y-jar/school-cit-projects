"""test_cleaning_rules.py - issue model and scaffold detection tests.

Jar
CIT 244: Python II, week 10

BUILD ROLE: each new rule in buildplan.md stage 2 gets a positive and a
negative test here. Do not test through the GUI.
DELIVER ROLE: test evidence for the detection engine and the fixture counts.
"""

# version: 0.1

from datetime import datetime
from decimal import Decimal

import cleaning_rules
from cleaning_rules import (
    Issue,
    apply_auto_fixes,
    detect_issues,
    parse_decimal,
    parse_supported_date,
    summarize_issues,
    uncleanable_row_indices,
)


def test_missing_values_split_by_critical_column() -> None:
    columns = [
        "employee_id",
        "first_name",
        "last_name",
        "email",
        "performance_score",
    ]
    rows = [
        {
            "employee_id": "1",
            "first_name": "",
            "last_name": "Doe",
            "email": "doe@example.com",
            "performance_score": "",
        }
    ]

    issues = detect_issues(rows, columns)
    missing = [issue for issue in issues if issue.code == "missing_value"]
    severities = sorted(issue.severity for issue in missing)

    assert severities == ["error", "warning"]


def test_duplicate_row_detected() -> None:
    columns = ["employee_id", "email"]
    row = {"employee_id": "1", "email": "a@example.com"}
    rows = [row, dict(row)]

    issues = detect_issues(rows, columns)
    duplicate_rows = [issue for issue in issues if issue.code == "duplicate_row"]

    assert len(duplicate_rows) == 1
    assert duplicate_rows[0].row_index == 1


def test_duplicate_id_detected_when_rows_differ() -> None:
    columns = ["employee_id", "email"]
    rows = [
        {"employee_id": "1", "email": "a@example.com"},
        {"employee_id": "1", "email": "b@example.com"},
    ]

    issues = detect_issues(rows, columns)
    duplicate_ids = [issue for issue in issues if issue.code == "duplicate_id"]

    assert len(duplicate_ids) == 1
    assert duplicate_ids[0].row_index == 1


def test_schema_issues_have_no_row_index() -> None:
    issues = detect_issues(
        [{"employee_id": "1"}],
        ["employee_id"],
        missing_columns=["last_name"],
        unexpected_columns=["notes"],
    )

    schema_issues = [
        issue
        for issue in issues
        if issue.code in {"missing_column", "unexpected_column"}
    ]

    assert len(schema_issues) == 2
    assert all(issue.row_index is None for issue in schema_issues)


def test_clean_row_has_no_issues() -> None:
    columns = ["employee_id", "email"]
    rows = [{"employee_id": "1", "email": "a@example.com"}]

    assert detect_issues(rows, columns) == []


def test_auto_fix_applies_only_suggested_values() -> None:
    rows = [{"email": "aATexample.com"}]
    issues = [
        Issue(
            code="email_at_sign",
            message="replace AT",
            severity="warning",
            auto_fixable=True,
            row_index=0,
            column="email",
            suggested_value="a@example.com",
        ),
        Issue(
            code="invalid_email",
            message="still bad",
            severity="error",
            auto_fixable=False,
            row_index=0,
            column="email",
        ),
    ]

    fixed_rows, applied = apply_auto_fixes(rows, issues)

    assert applied == 1
    assert fixed_rows[0]["email"] == "a@example.com"
    assert rows[0]["email"] == "aATexample.com"


def test_uncleanable_row_indices_use_error_severity() -> None:
    issues = [
        Issue("missing_value", "blank", "error", row_index=1),
        Issue("whitespace", "space", "info", row_index=2),
        Issue("unexpected_column", "schema", "warning"),
    ]

    assert uncleanable_row_indices(issues) == {1}


def test_summarize_issues_is_stable_and_sorted() -> None:
    issues = [
        Issue("duplicate_row", "dup", "error"),
        Issue("missing_value", "blank", "warning"),
        Issue("missing_value", "blank", "error"),
    ]

    assert summarize_issues(issues) == {"duplicate_row": 1, "missing_value": 2}


def test_parse_decimal_strips_money_format() -> None:
    assert parse_decimal("$53,176.67") == Decimal("53176.67")
    assert parse_decimal("") is None
    assert parse_decimal("not a number") is None


def test_parse_supported_date() -> None:
    parsed, date_format = parse_supported_date("22-Feb-2018")

    assert parsed == datetime(2018, 2, 22)
    assert date_format == "%d-%b-%Y"
    assert parse_supported_date("2020-13-40") == (None, None)
