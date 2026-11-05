"""test_force_clean.py - Force Clean engine tests.

Jar
CIT 244: Python II, week 10

BUILD ROLE: pin every inference, fill, clamp, duplicate rule, and raw-file
count produced by force_clean.py.
DELIVER ROLE: test evidence for the force-clean feature and the cleaned CSV.
"""

# version: 0.1

from pathlib import Path

import force_clean
import record_store

FIXTURES = Path(__file__).resolve().parent / "fixtures"
RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "employee_data_raw.csv"


def _make_dataset(rows: list[dict[str, str]]) -> record_store.Dataset:
    columns = list(rows[0].keys())
    return record_store.Dataset(
        path=None,
        columns=columns,
        rows=[dict(row) for row in rows],
        source_lines=list(range(2, 2 + len(rows))),
    )


def _base_row(**overrides: str) -> dict[str, str]:
    row = {
        "employee_id": "1",
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": "ada.lovelace@company.com",
        "phone": "(555) 123-4567",
        "department": "Sales",
        "hire_date": "2020-01-02",
        "salary": "50000.00",
        "age": "30",
        "city": "Raleigh",
        "state": "NC",
        "performance_score": "5",
    }
    row.update(overrides)
    return row


def test_force_clean_cases_fixture() -> None:
    dataset = record_store.load_csv(FIXTURES / "force_clean_cases.csv")
    result = force_clean.force_clean_dataset(dataset)
    report = result.report

    assert report.rows_in == 9
    assert report.rows_out == 7
    assert report.failed_rows == 1
    assert report.duplicates_removed == 1
    assert report.names_inferred == 1
    assert report.emails_inferred == 1
    assert report.phones_filled == 1
    assert report.dates_filled == 1
    assert report.dates_normalized == 1
    assert report.ambiguous_dates_resolved == 1
    assert report.salaries_filled == 1
    assert report.ages_filled == 1
    assert report.ages_clamped == 1
    assert report.performance_filled == 1
    assert report.performance_clamped == 1
    assert report.employee_ids_reassigned == 1
    assert report.whitespace_trimmed == 1
    assert report.remaining_issues == 0

    cleaned = {row["employee_id"]: row for row in result.cleaned_dataset.rows}
    failed = result.failed_dataset.rows

    assert cleaned["3"]["first_name"] == "Park"
    assert cleaned["3"]["last_name"] == "Jones"
    assert cleaned["4"]["email"] == "grace.hopper@company.com"
    assert cleaned["6"]["phone"] == "(000) 000-0000"
    assert cleaned["7"]["salary"] == "65000.00"
    assert cleaned["7"]["age"] == "40"
    assert cleaned["7"]["performance_score"] == "5"
    assert cleaned["8"]["hire_date"] == "2020-01-02"
    assert cleaned["8"]["age"] == "18"
    assert cleaned["8"]["performance_score"] == "10"
    assert cleaned["9"]["employee_id"] == "9"
    assert len(failed) == 1
    assert failed[0]["employee_id"] == "5"


def test_force_clean_raw_counts() -> None:
    dataset = record_store.load_csv(RAW_PATH)
    result = force_clean.force_clean_dataset(dataset)
    report = result.report

    assert report.rows_in == 1050
    assert report.rows_out == 1031
    assert report.failed_rows == 5
    assert report.duplicates_removed == 14
    assert report.names_inferred == 123
    assert report.emails_inferred == 38
    assert report.emails_normalized == 68
    assert report.phones_normalized == 91
    assert report.phones_replaced == 0
    assert report.phones_filled == 55
    assert report.dates_normalized == 83
    assert report.ambiguous_dates_resolved == 16
    assert report.dates_filled == 16
    assert report.salaries_normalized == 37
    assert report.salaries_filled == 46
    assert report.ages_filled == 38
    assert report.ages_clamped == 41
    assert report.performance_filled == 51
    assert report.performance_clamped == 0
    assert report.departments_normalized == 95
    assert report.departments_filled == 0
    assert report.cities_normalized == 0
    assert report.cities_filled == 0
    assert report.states_normalized == 0
    assert report.states_filled == 0
    assert report.whitespace_trimmed == 43
    assert report.employee_ids_generated == 0
    assert report.employee_ids_reassigned == 0
    assert report.remaining_issues == 0

    assert len(result.cleaned_dataset.rows) == 1031
    assert len(result.failed_dataset.rows) == 5
    assert len(
        {row["employee_id"] for row in result.cleaned_dataset.rows}
    ) == 1031


def test_force_clean_is_idempotent() -> None:
    dataset = record_store.load_csv(RAW_PATH)
    first = force_clean.force_clean_dataset(dataset)
    second = force_clean.force_clean_dataset(first.cleaned_dataset)
    report = second.report

    assert report.rows_in == 1031
    assert report.rows_out == 1031
    assert report.failed_rows == 0
    assert report.duplicates_removed == 0
    assert report.names_inferred == 0
    assert report.emails_inferred == 0
    assert report.phones_filled == 0
    assert report.dates_filled == 0
    assert report.salaries_filled == 0
    assert report.ages_filled == 0
    assert report.performance_filled == 0
    assert report.remaining_issues == 0
    assert second.cleaned_dataset.rows == first.cleaned_dataset.rows


def test_force_clean_does_not_mutate_source() -> None:
    dataset = record_store.load_csv(RAW_PATH)
    original_first_row = dict(dataset.rows[0])
    original_count = len(dataset.rows)

    force_clean.force_clean_dataset(dataset)

    assert dataset.rows[0] == original_first_row
    assert len(dataset.rows) == original_count


def test_force_clean_suffixes_duplicate_emails() -> None:
    rows = [
        _base_row(employee_id="1", first_name="Ada", last_name="Lovelace"),
        _base_row(
            employee_id="2",
            first_name="Grace",
            last_name="Hopper",
            email="ada.lovelace@company.com",
        ),
    ]
    result = force_clean.force_clean_dataset(_make_dataset(rows))
    emails = [row["email"] for row in result.cleaned_dataset.rows]

    assert emails == [
        "ada.lovelace@company.com",
        "ada.lovelace2@company.com",
    ]


def test_force_clean_generates_missing_id() -> None:
    rows = [
        _base_row(employee_id="5"),
        _base_row(
            employee_id="",
            first_name="Grace",
            last_name="Hopper",
            email="grace.hopper@company.com",
        ),
    ]
    result = force_clean.force_clean_dataset(_make_dataset(rows))

    assert result.report.employee_ids_generated == 1
    assert result.cleaned_dataset.rows[1]["employee_id"] == "6"
