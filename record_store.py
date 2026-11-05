"""record_store.py - CleanDesk CSV loading and writing.

Jar
CIT 244: Python II, week 10

What it does:
Loads a CSV into a Dataset, reports schema differences against the employee
contract, and writes a cleaned copy or a failed-records file. The original
file is never overwritten.

How to use:
    from record_store import load_csv, write_cleaned_copy
    dataset = load_csv("data/employee_data_raw.csv")
    write_cleaned_copy(dataset, "data/employee_data_cleaned.csv")

BUILD ROLE:
Keep this module free of cleaning rules and Tkinter. Follow buildplan.md
stage 1 and psd sections 3.1, 3.2, and 3.7. Any new CSV edge case gets a
test in tests/test_record_store.py.

DELIVER ROLE:
This module is the data-safety evidence. The write guard is the proof that
CleanDesk does not touch the original file. Cite it by line in the write-up.
"""

# version: 0.1.1

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

from cleaning_rules import EXPECTED_COLUMNS


class DataLoadError(Exception):
    """Raised when a CSV cannot be opened or has no usable data."""


@dataclass
class Dataset:
    """A loaded CSV and the schema notes gathered during loading."""

    path: Path | None
    columns: list[str]
    rows: list[dict[str, str]]
    source_lines: list[int]
    blank_rows_skipped: int = 0
    missing_columns: list[str] = field(default_factory=list)
    unexpected_columns: list[str] = field(default_factory=list)
    duplicate_headers: list[str] = field(default_factory=list)
    extra_cell_rows: dict[int, list[str]] = field(default_factory=dict)


def _normalized_header(name: str) -> str:
    """Compare headers without case or repeated whitespace getting in the way."""

    return re.sub(r"\s+", "_", name.strip().lower())


def _unique_headers(header: list[str]) -> tuple[list[str], list[str]]:
    """Return headers with duplicate names suffixed, plus the duplicate list."""

    columns: list[str] = []
    duplicates: list[str] = []
    used: set[str] = set()

    for raw_name in header:
        name = raw_name.strip()
        if name == "":
            raise DataLoadError("The header row contains an empty column name.")
        if name not in used:
            columns.append(name)
            used.add(name)
            continue

        duplicates.append(name)
        suffix = 2
        candidate = f"{name}_{suffix}"
        while candidate in used:
            suffix += 1
            candidate = f"{name}_{suffix}"
        columns.append(candidate)
        used.add(candidate)

    return columns, duplicates


def _is_blank_row(row: list[str]) -> bool:
    """A row is blank when every cell is empty or whitespace."""

    return all(cell.strip() == "" for cell in row)


def load_csv(path: str | Path) -> Dataset:
    """Load a CSV, skip blank rows, and report schema differences.

    Raises DataLoadError for a missing file, an empty file, a header-only
    file, or an empty header name. Short rows are padded. Long rows keep the
    known columns and report their extra cells.
    """

    csv_path = Path(path)

    if not csv_path.exists():
        raise DataLoadError(f"File not found: {csv_path}")
    if not csv_path.is_file():
        raise DataLoadError(f"Path is not a file: {csv_path}")

    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header is None or _is_blank_row(header):
                raise DataLoadError("The selected file is empty.")

            columns, duplicate_headers = _unique_headers(header)
            rows: list[dict[str, str]] = []
            source_lines: list[int] = []
            blank_rows_skipped = 0
            extra_cell_rows: dict[int, list[str]] = {}

            for source_line, raw_row in enumerate(reader, start=2):
                if _is_blank_row(raw_row):
                    blank_rows_skipped += 1
                    continue

                if len(raw_row) < len(columns):
                    raw_row = raw_row + [""] * (len(columns) - len(raw_row))
                elif len(raw_row) > len(columns):
                    extra_cell_rows[source_line] = raw_row[len(columns):]
                    raw_row = raw_row[: len(columns)]

                rows.append(dict(zip(columns, raw_row, strict=True)))
                source_lines.append(source_line)

    except UnicodeDecodeError as error:
        raise DataLoadError(
            "The file is not valid UTF-8 text. Export it as UTF-8 CSV."
        ) from error
    except csv.Error as error:
        raise DataLoadError(f"The CSV could not be parsed: {error}") from error

    if not rows:
        raise DataLoadError("The file has a header but no data rows.")

    expected_headers = set(EXPECTED_COLUMNS)
    known_headers = {_normalized_header(column) for column in columns}
    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in known_headers
    ]
    unexpected_columns = [
        column
        for column in columns
        if _normalized_header(column) not in expected_headers
    ]

    return Dataset(
        path=csv_path,
        columns=columns,
        rows=rows,
        source_lines=source_lines,
        blank_rows_skipped=blank_rows_skipped,
        missing_columns=missing_columns,
        unexpected_columns=unexpected_columns,
        duplicate_headers=duplicate_headers,
        extra_cell_rows=extra_cell_rows,
    )


def write_cleaned_copy(dataset: Dataset, output_path: str | Path) -> Path:
    """Write the working rows to a new CSV. Refuse to overwrite the source."""

    destination = Path(output_path)

    if dataset.path is not None:
        try:
            same_file = destination.resolve() == dataset.path.resolve()
        except OSError:
            same_file = False
        if same_file:
            raise ValueError(
                "CleanDesk never overwrites the original file. "
                "Choose a new cleaned-copy path."
            )

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=dataset.columns,
            extrasaction="ignore",
            restval="",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(dataset.rows)

    return destination


def write_failed_records(
    dataset: Dataset, row_indices: set[int] | list[int], output_path: str | Path
) -> Path:
    """Write only the selected working rows, with the original header order."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    selected_rows = [
        dataset.rows[index]
        for index in sorted(set(row_indices))
        if 0 <= index < len(dataset.rows)
    ]

    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=dataset.columns,
            extrasaction="ignore",
            restval="",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(selected_rows)

    return destination


def suggest_cleaned_path(source_path: str | Path) -> Path:
    """Return <stem>_cleaned.<suffix> beside the source file."""

    source = Path(source_path)
    suffix = source.suffix if source.suffix else ".csv"
    return source.with_name(f"{source.stem}_cleaned{suffix}")


def suggest_failed_path(source_path: str | Path | None) -> Path:
    """Return failed_records.csv beside the source when possible."""

    if source_path is None:
        return Path("failed_records.csv")
    source = Path(source_path)
    return source.parent / "failed_records.csv"


def describe_schema(dataset: Dataset) -> str:
    """Build a short, human-readable schema summary for the status area."""

    notes: list[str] = []
    if dataset.missing_columns:
        notes.append("missing: " + ", ".join(dataset.missing_columns))
    if dataset.unexpected_columns:
        notes.append("unexpected: " + ", ".join(dataset.unexpected_columns))
    if dataset.duplicate_headers:
        notes.append("duplicate headers: " + ", ".join(dataset.duplicate_headers))
    if dataset.blank_rows_skipped:
        notes.append(f"blank rows skipped: {dataset.blank_rows_skipped}")
    if dataset.extra_cell_rows:
        notes.append(f"rows with extra cells: {len(dataset.extra_cell_rows)}")

    if not notes:
        return "Schema matches the employee contract."
    return "; ".join(notes)
