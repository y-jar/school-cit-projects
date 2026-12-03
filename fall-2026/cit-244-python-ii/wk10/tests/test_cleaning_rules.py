"""test_cleaning_rules.py - issue model and detection rule tests.

Jar
CIT 244: Python II, week 10

BUILD ROLE: each rule in buildplan.md stage 2 gets a positive and a
negative test here. Do not test through the GUI.
DELIVER ROLE: test evidence for the detection engine, the auto-fix path,
and the fixture counts.
"""

# version: 0.3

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

BASE_ROW: dict[str, str] = {
    "employee_id": "1",
    "first_name": "Ada",
    "last_name": "Lovelace",
    "email": "ada@example.com",
    "phone": "(555) 123-4567",
    "department": "Sales",
    "hire_date": "2020-01-02",
    "salary": "50000.00",
    "age": "30",
    "city": "Raleigh",
    "state": "NC",
    "performance_score": "5",
}


def make_row(**overrides: str) -> dict[str, str]:
    """Return a clean employee row with the requested fields replaced."""

    row = dict(BASE_ROW)
    row.update(overrides)
    return row


def codes_for(**overrides: str) -> set[str]:
    """Return the issue codes produced by one row with the given overrides."""

    row = make_row(**overrides)
    issues = detect_issues([row], list(row.keys()))
    return {issue.code for issue in issues}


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


def test_clean_full_row_has_no_issues() -> None:
    row = make_row()

    assert detect_issues([row], list(row.keys())) == []


def test_detect_issues_skips_absent_columns() -> None:
    rows = [{"name": "Ada", "amount": "5"}]

    assert detect_issues(rows, ["name", "amount"]) == []


def test_email_at_sign_is_auto_fixable() -> None:
    issues = detect_issues(
        [make_row(email="deborah.hallATcompany.com")], list(BASE_ROW.keys())
    )
    issue = next(issue for issue in issues if issue.code == "email_at_sign")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "deborah.hall@company.com"


def test_invalid_email() -> None:
    assert "invalid_email" in codes_for(email="not-an-email")


def test_date_format_is_auto_fixable() -> None:
    issues = detect_issues(
        [make_row(hire_date="22-Feb-2018")], list(BASE_ROW.keys())
    )
    issue = next(issue for issue in issues if issue.code == "date_format")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "2018-02-22"


def test_ambiguous_slash_date_is_not_auto_fixed() -> None:
    codes = codes_for(hire_date="01/02/2020")

    assert "ambiguous_date" in codes
    assert "date_format" not in codes


def test_invalid_date() -> None:
    assert "invalid_date" in codes_for(hire_date="2020-13-40")


def test_phone_format_is_auto_fixable() -> None:
    issues = detect_issues([make_row(phone="8923132465")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "phone_format")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "(892) 313-2465"


def test_invalid_phone() -> None:
    assert "invalid_phone" in codes_for(phone="12345")


def test_salary_format_is_auto_fixable() -> None:
    issues = detect_issues(
        [make_row(salary="$53,176.67")], list(BASE_ROW.keys())
    )
    issue = next(issue for issue in issues if issue.code == "salary_format")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "53176.67"


def test_negative_salary_is_an_error() -> None:
    issues = detect_issues([make_row(salary="-100")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "negative_salary")

    assert issue.severity == "error"
    assert not issue.auto_fixable


def test_invalid_salary() -> None:
    assert "invalid_salary" in codes_for(salary="abc")


def test_age_out_of_range() -> None:
    assert "age_out_of_range" in codes_for(age="10")


def test_invalid_age() -> None:
    assert "invalid_age" in codes_for(age="ten")


def test_performance_out_of_range() -> None:
    assert "performance_out_of_range" in codes_for(performance_score="11")


def test_invalid_performance() -> None:
    assert "invalid_performance" in codes_for(performance_score="high")


def test_department_format_is_auto_fixable() -> None:
    issues = detect_issues([make_row(department="hr")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "department_format")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "HR"


def test_ambiguous_department_is_an_error() -> None:
    issues = detect_issues([make_row(department="M")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "ambiguous_department")

    assert issue.severity == "error"
    assert not issue.auto_fixable


def test_unknown_department_is_a_warning() -> None:
    issues = detect_issues(
        [make_row(department="Legal Services")], list(BASE_ROW.keys())
    )
    issue = next(issue for issue in issues if issue.code == "unknown_department")

    assert issue.severity == "warning"


def test_whitespace_is_auto_fixable() -> None:
    issues = detect_issues([make_row(first_name="  Ada  ")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "whitespace")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "Ada"


def test_state_format_is_auto_fixable() -> None:
    issues = detect_issues([make_row(state="nc")], list(BASE_ROW.keys()))
    issue = next(issue for issue in issues if issue.code == "state_format")

    assert issue.auto_fixable is True
    assert issue.suggested_value == "NC"


def test_invalid_state() -> None:
    assert "invalid_state" in codes_for(state="North Carolina")


def test_auto_fix_then_detect_is_clean() -> None:
    row = make_row(
        first_name="  Ada  ",
        email="adaATexample.com",
        phone="5551234567",
        department="hr",
        hire_date="22-Feb-2018",
        salary="$50,000.00",
        state="nc",
    )
    columns = list(row.keys())
    issues = detect_issues([row], columns)

    fixed_rows, applied = apply_auto_fixes([row], issues)

    assert applied == 7
    assert detect_issues(fixed_rows, columns) == []


def test_auto_fix_is_idempotent() -> None:
    row = make_row(email="adaATexample.com", phone="5551234567")
    columns = list(row.keys())
    issues = detect_issues([row], columns)

    fixed_rows, first_applied = apply_auto_fixes([row], issues)
    remaining_issues = detect_issues(fixed_rows, columns)
    fixed_again, second_applied = apply_auto_fixes(
        fixed_rows, remaining_issues
    )

    assert first_applied == 2
    assert second_applied == 0
    assert fixed_again == fixed_rows
