"""test_fixtures.py - exact issue counts for the ten fixture files.

Jar
CIT 244: Python II, week 10

BUILD ROLE: buildplan.md stage 9. Every fixture in tests/fixtures/README.md
gets a pytest assertion here. Counts are exact, not ranges.
DELIVER ROLE: the test evidence that the app handles each required CSV case
and still reports the expected raw-file baseline.
"""

# version: 0.2

from pathlib import Path

import pytest

import cleaning_rules
import record_store

FIXTURES = Path(__file__).resolve().parent / "fixtures"
RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "employee_data_raw.csv"


def _load(name: str) -> record_store.Dataset:
    return record_store.load_csv(FIXTURES / name)


def _issues(name: str) -> list[cleaning_rules.Issue]:
    dataset = _load(name)
    return cleaning_rules.detect_issues(
        dataset.rows,
        dataset.columns,
        dataset.missing_columns,
        dataset.unexpected_columns,
        dataset.source_lines,
    )


def _counts(name: str) -> dict[str, int]:
    return cleaning_rules.summarize_issues(_issues(name))


def test_clean_employees() -> None:
    dataset = _load("clean_employees.csv")

    assert len(dataset.rows) == 3
    assert _counts("clean_employees.csv") == {}


def test_one_duplicate() -> None:
    assert _counts("one_duplicate.csv") == {"duplicate_row": 1}


def test_blank_rows() -> None:
    dataset = _load("blank_rows.csv")

    assert len(dataset.rows) == 2
    assert dataset.blank_rows_skipped == 3
    assert _counts("blank_rows.csv") == {}


def test_missing_values() -> None:
    issues = _issues("missing_values.csv")
    missing = [issue for issue in issues if issue.code == "missing_value"]

    assert _counts("missing_values.csv") == {"missing_value": 2}
    assert sorted(issue.severity for issue in missing) == ["error", "warning"]


def test_invalid_emails() -> None:
    assert _counts("invalid_emails.csv") == {
        "email_at_sign": 1,
        "invalid_email": 1,
    }


def test_inconsistent_dates() -> None:
    assert _counts("inconsistent_dates.csv") == {
        "ambiguous_date": 1,
        "date_format": 2,
        "invalid_date": 1,
    }


def test_mixed_salary() -> None:
    assert _counts("mixed_salary.csv") == {
        "invalid_salary": 1,
        "negative_salary": 1,
        "salary_format": 1,
    }


def test_all_problems() -> None:
    assert _counts("all_problems.csv") == {
        "ambiguous_department": 1,
        "age_out_of_range": 1,
        "date_format": 1,
        "duplicate_row": 1,
        "invalid_email": 1,
        "missing_value": 1,
        "performance_out_of_range": 1,
        "salary_format": 1,
        "whitespace": 1,
    }


def test_schema_mismatch() -> None:
    dataset = _load("schema_mismatch.csv")

    assert len(dataset.missing_columns) == 9
    assert dataset.unexpected_columns == ["notes"]
    assert _counts("schema_mismatch.csv") == {
        "missing_column": 9,
        "unexpected_column": 1,
    }


def test_empty_file() -> None:
    with pytest.raises(record_store.DataLoadError):
        _load("empty.csv")


def test_raw_baseline_counts() -> None:
    dataset = record_store.load_csv(RAW_PATH)
    issues = cleaning_rules.detect_issues(
        dataset.rows,
        dataset.columns,
        dataset.missing_columns,
        dataset.unexpected_columns,
        dataset.source_lines,
    )

    assert cleaning_rules.summarize_issues(issues) == {
        "age_out_of_range": 41,
        "ambiguous_date": 16,
        "date_format": 67,
        "department_format": 95,
        "duplicate_row": 14,
        "email_at_sign": 40,
        "missing_value": 381,
        "phone_format": 91,
        "salary_format": 37,
        "whitespace": 43,
    }


def test_raw_auto_fix_result() -> None:
    dataset = record_store.load_csv(RAW_PATH)
    issues = cleaning_rules.detect_issues(
        dataset.rows,
        dataset.columns,
        dataset.missing_columns,
        dataset.unexpected_columns,
        dataset.source_lines,
    )

    fixed_rows, applied = cleaning_rules.apply_auto_fixes(dataset.rows, issues)
    remaining = cleaning_rules.detect_issues(
        fixed_rows,
        dataset.columns,
        dataset.missing_columns,
        dataset.unexpected_columns,
        dataset.source_lines,
    )

    assert applied == 373
    assert cleaning_rules.summarize_issues(remaining) == {
        "age_out_of_range": 41,
        "ambiguous_date": 16,
        "duplicate_row": 14,
        "missing_value": 381,
    }

    fixed_again, second_applied = cleaning_rules.apply_auto_fixes(
        fixed_rows, remaining
    )

    assert second_applied == 0
    assert fixed_again == fixed_rows
