"""test_record_store.py - CSV loading and write-safety tests.

Jar
CIT 244: Python II, week 10

BUILD ROLE: prove the edge cases in buildplan.md stage 1 before adding
cleaning rules. Expand this file as new schema cases appear.
DELIVER ROLE: test evidence for the data layer and the no-overwrite rule.
"""

# version: 0.1

import csv
from pathlib import Path

import pytest

from record_store import (
    DataLoadError,
    load_csv,
    suggest_cleaned_path,
    write_cleaned_copy,
    write_failed_records,
)

RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "employee_data_raw.csv"


def test_loads_raw_employee_csv() -> None:
    dataset = load_csv(RAW_PATH)

    assert len(dataset.rows) == 1050
    assert len(dataset.columns) == 12
    assert dataset.blank_rows_skipped == 0
    assert dataset.missing_columns == []
    assert dataset.unexpected_columns == []


def test_empty_file_raises(tmp_path: Path) -> None:
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(DataLoadError):
        load_csv(empty_file)


def test_header_only_file_raises(tmp_path: Path) -> None:
    header_only = tmp_path / "header_only.csv"
    header_only.write_text("employee_id,email\n", encoding="utf-8")

    with pytest.raises(DataLoadError):
        load_csv(header_only)


def test_blank_rows_are_skipped(tmp_path: Path) -> None:
    csv_path = tmp_path / "blank_rows.csv"
    csv_path.write_text(
        "employee_id,email\n"
        "1,a@example.com\n"
        "\n"
        "2,b@example.com\n"
        ",,\n",
        encoding="utf-8",
    )

    dataset = load_csv(csv_path)

    assert len(dataset.rows) == 2
    assert dataset.blank_rows_skipped == 2


def test_missing_and_unexpected_columns_are_reported(tmp_path: Path) -> None:
    csv_path = tmp_path / "schema.csv"
    csv_path.write_text(
        "employee_id,first_name,email,notes\n"
        "1,Ada,ada@example.com,keep this\n",
        encoding="utf-8",
    )

    dataset = load_csv(csv_path)

    assert "last_name" in dataset.missing_columns
    assert "phone" in dataset.missing_columns
    assert dataset.unexpected_columns == ["notes"]


def test_short_rows_are_padded(tmp_path: Path) -> None:
    csv_path = tmp_path / "short.csv"
    csv_path.write_text(
        "employee_id,first_name,email\n"
        "1,Ada\n",
        encoding="utf-8",
    )

    dataset = load_csv(csv_path)

    assert dataset.rows[0]["email"] == ""


def test_extra_cells_are_reported_not_shifted(tmp_path: Path) -> None:
    csv_path = tmp_path / "long.csv"
    csv_path.write_text(
        "employee_id,email\n"
        "1,a@example.com,unexpected\n",
        encoding="utf-8",
    )

    dataset = load_csv(csv_path)

    assert dataset.rows[0]["email"] == "a@example.com"
    assert dataset.extra_cell_rows == {2: ["unexpected"]}


def test_duplicate_headers_are_disambiguated(tmp_path: Path) -> None:
    csv_path = tmp_path / "dup_headers.csv"
    csv_path.write_text(
        "employee_id,email,email\n"
        "1,a@example.com,b@example.com\n",
        encoding="utf-8",
    )

    dataset = load_csv(csv_path)

    assert dataset.columns == ["employee_id", "email", "email_2"]
    assert dataset.duplicate_headers == ["email"]


def test_write_cleaned_copy_refuses_original(tmp_path: Path) -> None:
    csv_path = tmp_path / "source.csv"
    csv_path.write_text(
        "employee_id,email\n"
        "1,a@example.com\n",
        encoding="utf-8",
    )
    dataset = load_csv(csv_path)

    with pytest.raises(ValueError):
        write_cleaned_copy(dataset, csv_path)


def test_write_cleaned_copy_writes_new_file(tmp_path: Path) -> None:
    csv_path = tmp_path / "source.csv"
    csv_path.write_text(
        "employee_id,email\n"
        "1,a@example.com\n",
        encoding="utf-8",
    )
    original_bytes = csv_path.read_bytes()
    dataset = load_csv(csv_path)
    output_path = tmp_path / "source_cleaned.csv"

    written = write_cleaned_copy(dataset, output_path)

    assert written == output_path
    assert output_path.exists()
    assert csv_path.read_bytes() == original_bytes


def test_write_failed_records_writes_only_selected_rows(tmp_path: Path) -> None:
    csv_path = tmp_path / "source.csv"
    csv_path.write_text(
        "employee_id,email\n"
        "1,a@example.com\n"
        "2,b@example.com\n"
        "3,c@example.com\n",
        encoding="utf-8",
    )
    dataset = load_csv(csv_path)
    output_path = tmp_path / "failed_records.csv"

    write_failed_records(dataset, {1}, output_path)

    with output_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 1
    assert rows[0]["employee_id"] == "2"


def test_suggest_cleaned_path() -> None:
    result = suggest_cleaned_path("/tmp/employee_data_raw.csv")

    assert result == Path("/tmp/employee_data_raw_cleaned.csv")
