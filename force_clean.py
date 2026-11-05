"""force_clean.py - CleanDesk force-clean engine and CLI.

Jar
CIT 244: Python II, week 10

What it does:
Rebuilds an employee dataset so the cleaned output has no remaining row
issues. It infers names from emails, emails from names, fills numeric gaps
with medians, fills categories with modes, normalizes formats, removes exact
duplicates, reassigns duplicate ids, and sends rows with no usable identity
to the failed set.

How to use:
    python3 force_clean.py
    python3 force_clean.py data/employee_data_raw.csv cleaned.csv failed.csv

BUILD ROLE:
Keep this module independent of Tkinter. The GUI button and the CLI both call
force_clean_dataset(). Every substitution is counted in ForceCleanReport so
the deliverable can state exactly what was inferred or invented.

DELIVER ROLE:
This is the force-clean code review subject. The report is the evidence that
the app fixes the file automatically and still sends unresolvable rows to
failed_records.csv.
"""

# version: 0.1

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import cleaning_rules
import record_store

PHONE_PLACEHOLDER: str = "(000) 000-0000"
FALLBACK_DEPARTMENT: str = "Sales"
FALLBACK_CITY: str = "New York"
FALLBACK_STATE: str = "TX"
EMAIL_DOMAIN: str = "company.com"


@dataclass
class ForceCleanReport:
    """Counts every action Force Clean takes."""

    rows_in: int = 0
    rows_out: int = 0
    failed_rows: int = 0
    duplicates_removed: int = 0
    names_inferred: int = 0
    emails_inferred: int = 0
    emails_normalized: int = 0
    phones_normalized: int = 0
    phones_replaced: int = 0
    phones_filled: int = 0
    dates_normalized: int = 0
    ambiguous_dates_resolved: int = 0
    dates_filled: int = 0
    salaries_normalized: int = 0
    salaries_filled: int = 0
    ages_filled: int = 0
    ages_clamped: int = 0
    performance_filled: int = 0
    performance_clamped: int = 0
    departments_normalized: int = 0
    departments_filled: int = 0
    cities_normalized: int = 0
    cities_filled: int = 0
    states_normalized: int = 0
    states_filled: int = 0
    whitespace_trimmed: int = 0
    employee_ids_generated: int = 0
    employee_ids_reassigned: int = 0
    remaining_issues: int = 0

    def as_text(self) -> str:
        """Return a stable, human-readable report for CLI and GUI output."""

        lines = [
            "Force Clean Report",
            f"rows_in: {self.rows_in}",
            f"rows_out: {self.rows_out}",
            f"failed_rows: {self.failed_rows}",
            f"duplicates_removed: {self.duplicates_removed}",
            f"names_inferred: {self.names_inferred}",
            f"emails_inferred: {self.emails_inferred}",
            f"emails_normalized: {self.emails_normalized}",
            f"phones_normalized: {self.phones_normalized}",
            f"phones_replaced: {self.phones_replaced}",
            f"phones_filled: {self.phones_filled}",
            f"dates_normalized: {self.dates_normalized}",
            f"ambiguous_dates_resolved: {self.ambiguous_dates_resolved}",
            f"dates_filled: {self.dates_filled}",
            f"salaries_normalized: {self.salaries_normalized}",
            f"salaries_filled: {self.salaries_filled}",
            f"ages_filled: {self.ages_filled}",
            f"ages_clamped: {self.ages_clamped}",
            f"performance_filled: {self.performance_filled}",
            f"performance_clamped: {self.performance_clamped}",
            f"departments_normalized: {self.departments_normalized}",
            f"departments_filled: {self.departments_filled}",
            f"cities_normalized: {self.cities_normalized}",
            f"cities_filled: {self.cities_filled}",
            f"states_normalized: {self.states_normalized}",
            f"states_filled: {self.states_filled}",
            f"whitespace_trimmed: {self.whitespace_trimmed}",
            f"employee_ids_generated: {self.employee_ids_generated}",
            f"employee_ids_reassigned: {self.employee_ids_reassigned}",
            f"remaining_issues: {self.remaining_issues}",
        ]
        return "\n".join(lines)


@dataclass
class ForceCleanResult:
    """The cleaned dataset, the failed dataset, and the action report."""

    cleaned_dataset: record_store.Dataset
    failed_dataset: record_store.Dataset
    report: ForceCleanReport


def _column_map(columns: list[str]) -> dict[str, str]:
    """Map canonical employee column names to the real headers."""

    mapping: dict[str, str] = {}
    for column in columns:
        mapping[cleaning_rules.normalize_column_name(column)] = column
    return mapping


def _text(row: dict[str, str], column: str | None) -> str:
    if column is None:
        return ""
    return str(row.get(column, ""))


def _title(text: str) -> str:
    return text.strip().title()


def _name_from_email(email: str) -> tuple[str, str]:
    """Split an email local part into a first and last name."""

    if "@" not in email:
        return "", ""
    local = email.split("@", 1)[0].lower()
    parts = [
        re.sub(r"\d+$", "", part)
        for part in re.split(r"[._-]+", local)
        if part
    ]
    if len(parts) < 2:
        return "", ""
    return _title(parts[0]), _title(parts[-1])


def _email_from_names(first_name: str, last_name: str) -> str:
    """Build first.last@company.com when both names are present."""

    first = re.sub(r"[^a-z0-9]+", "", first_name.lower())
    last = re.sub(r"[^a-z0-9]+", "", last_name.lower())
    if not first or not last:
        return ""
    return f"{first}.{last}@{EMAIL_DOMAIN}"


def _unique_email(candidate: str, used: set[str]) -> str:
    """Return a unique email, adding a numeric suffix when needed."""

    if candidate not in used:
        used.add(candidate)
        return candidate

    local, domain = candidate.split("@", 1)
    base = re.sub(r"\d+$", "", local)
    suffix = 2
    while f"{base}{suffix}@{domain}" in used:
        suffix += 1
    result = f"{base}{suffix}@{domain}"
    used.add(result)
    return result


def _valid_email(value: str) -> bool:
    return cleaning_rules.EMAIL_PATTERN.fullmatch(value) is not None


def _is_ambiguous_slash_date(value: str) -> bool:
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value.strip())
    if match is None:
        return False
    first = int(match.group(1))
    second = int(match.group(2))
    return first <= 12 and second <= 12


def _median_decimal(values: list[Decimal]) -> Decimal:
    if not values:
        return Decimal("0")
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / Decimal("2")


def _median_int(values: list[int]) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return int(round((ordered[middle - 1] + ordered[middle]) / 2))


def _median_date(values: list[datetime]) -> datetime | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def _mode(values: list[str], fallback: str) -> str:
    if not values:
        return fallback
    return Counter(values).most_common(1)[0][0]


def _reference_values(
    dataset: record_store.Dataset,
    column_map: dict[str, str],
) -> dict[str, object]:
    """Compute medians and modes from the populated source values."""

    salary_values: list[Decimal] = []
    age_values: list[int] = []
    performance_values: list[int] = []
    date_values: list[datetime] = []
    department_values: list[str] = []
    city_values: list[str] = []
    state_values: list[str] = []

    salary_column = column_map.get("salary")
    age_column = column_map.get("age")
    performance_column = column_map.get("performance_score")
    date_column = column_map.get("hire_date")
    department_column = column_map.get("department")
    city_column = column_map.get("city")
    state_column = column_map.get("state")

    for row in dataset.rows:
        salary_text = _text(row, salary_column).strip()
        if salary_text:
            amount = cleaning_rules.parse_decimal(salary_text)
            if amount is not None and amount >= 0:
                salary_values.append(amount)

        age_text = _text(row, age_column).strip()
        if age_text:
            try:
                age = int(age_text)
                if cleaning_rules.AGE_MIN <= age <= cleaning_rules.AGE_MAX:
                    age_values.append(age)
            except ValueError:
                pass

        performance_text = _text(row, performance_column).strip()
        if performance_text:
            try:
                score = int(performance_text)
                if (
                    cleaning_rules.PERFORMANCE_MIN
                    <= score
                    <= cleaning_rules.PERFORMANCE_MAX
                ):
                    performance_values.append(score)
            except ValueError:
                pass

        date_text = _text(row, date_column).strip()
        if date_text:
            parsed, _ = cleaning_rules.parse_supported_date(date_text)
            if parsed is not None:
                date_values.append(parsed)

        department_text = _text(row, department_column).strip()
        if department_text:
            key = re.sub(r"\s+", " ", department_text.lower())
            canonical = cleaning_rules.DEPARTMENT_CANONICAL_MAP.get(key)
            if canonical is not None:
                department_values.append(canonical)

        city_text = _text(row, city_column).strip()
        if city_text:
            city_values.append(_title(city_text))

        state_text = _text(row, state_column).strip()
        if re.fullmatch(r"[A-Za-z]{2}", state_text):
            state_values.append(state_text.upper())

    reference_date = _median_date(date_values)
    return {
        "salary": _median_decimal(salary_values),
        "age": _median_int(age_values),
        "performance": _median_int(performance_values),
        "date": reference_date,
        "department": _mode(department_values, FALLBACK_DEPARTMENT),
        "city": _mode(city_values, FALLBACK_CITY),
        "state": _mode(state_values, FALLBACK_STATE),
    }


def _normalize_row(
    row: dict[str, str],
    columns: list[str],
    column_map: dict[str, str],
    reference: dict[str, object],
    report: ForceCleanReport,
) -> dict[str, str]:
    """Normalize formats and infer identity fields for one row."""

    normalized = {column: str(row.get(column, "")) for column in columns}

    for column in columns:
        value = normalized[column]
        stripped = value.strip()
        if value != stripped:
            report.whitespace_trimmed += 1
            normalized[column] = stripped

    email_column = column_map.get("email")
    first_column = column_map.get("first_name")
    last_column = column_map.get("last_name")

    email = normalized.get(email_column, "") if email_column else ""
    if email:
        fixed = email
        if "AT" in fixed and "@" not in fixed:
            fixed = fixed.replace("AT", "@")
        fixed = fixed.lower()
        if fixed != email:
            report.emails_normalized += 1
        if _valid_email(fixed):
            email = fixed
        else:
            email = ""
    else:
        email = ""

    first_name = normalized.get(first_column, "") if first_column else ""
    last_name = normalized.get(last_column, "") if last_column else ""

    if email and (not first_name or not last_name):
        inferred_first, inferred_last = _name_from_email(email)
        if not first_name and inferred_first:
            first_name = inferred_first
            report.names_inferred += 1
        if not last_name and inferred_last:
            last_name = inferred_last
            report.names_inferred += 1

    if not email and first_name and last_name:
        candidate = _email_from_names(first_name, last_name)
        if candidate:
            email = candidate
            report.emails_inferred += 1

    if first_column:
        normalized[first_column] = first_name
    if last_column:
        normalized[last_column] = last_name
    if email_column:
        normalized[email_column] = email

    phone_column = column_map.get("phone")
    if phone_column:
        phone = normalized[phone_column]
        if phone:
            digits = re.sub(r"\D", "", phone)
            if len(digits) == 10:
                canonical = f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
                if phone != canonical:
                    report.phones_normalized += 1
                normalized[phone_column] = canonical
            else:
                normalized[phone_column] = PHONE_PLACEHOLDER
                report.phones_replaced += 1

    date_column = column_map.get("hire_date")
    if date_column:
        date_text = normalized[date_column]
        if date_text:
            parsed, date_format = cleaning_rules.parse_supported_date(date_text)
            if parsed is None:
                normalized[date_column] = ""
                report.dates_filled += 1
            else:
                if _is_ambiguous_slash_date(date_text):
                    report.ambiguous_dates_resolved += 1
                iso = parsed.strftime(cleaning_rules.DATE_OUTPUT_FORMAT)
                if date_text != iso:
                    report.dates_normalized += 1
                normalized[date_column] = iso

    salary_column = column_map.get("salary")
    if salary_column:
        salary_text = normalized[salary_column]
        if salary_text:
            amount = cleaning_rules.parse_decimal(salary_text)
            if amount is None or amount < 0:
                normalized[salary_column] = ""
                report.salaries_filled += 1
            else:
                cleaned = salary_text.replace("$", "").replace(",", "").strip()
                if cleaned != salary_text:
                    report.salaries_normalized += 1
                normalized[salary_column] = cleaned

    age_column = column_map.get("age")
    if age_column:
        age_text = normalized[age_column]
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                normalized[age_column] = ""
                report.ages_filled += 1
            else:
                if age < cleaning_rules.AGE_MIN:
                    age = cleaning_rules.AGE_MIN
                    report.ages_clamped += 1
                elif age > cleaning_rules.AGE_MAX:
                    age = cleaning_rules.AGE_MAX
                    report.ages_clamped += 1
                normalized[age_column] = str(age)

    performance_column = column_map.get("performance_score")
    if performance_column:
        score_text = normalized[performance_column]
        if score_text:
            try:
                score = int(score_text)
            except ValueError:
                normalized[performance_column] = ""
                report.performance_filled += 1
            else:
                if score < cleaning_rules.PERFORMANCE_MIN:
                    score = cleaning_rules.PERFORMANCE_MIN
                    report.performance_clamped += 1
                elif score > cleaning_rules.PERFORMANCE_MAX:
                    score = cleaning_rules.PERFORMANCE_MAX
                    report.performance_clamped += 1
                normalized[performance_column] = str(score)

    department_column = column_map.get("department")
    if department_column:
        department_text = normalized[department_column]
        if department_text:
            key = re.sub(r"\s+", " ", department_text.lower())
            canonical = cleaning_rules.DEPARTMENT_CANONICAL_MAP.get(key)
            if canonical is not None:
                if department_text != canonical:
                    report.departments_normalized += 1
                normalized[department_column] = canonical
            else:
                normalized[department_column] = ""
                report.departments_filled += 1

    city_column = column_map.get("city")
    if city_column:
        city_text = normalized[city_column]
        if city_text:
            clean_city = _title(city_text)
            if clean_city != city_text:
                report.cities_normalized += 1
            normalized[city_column] = clean_city

    state_column = column_map.get("state")
    if state_column:
        state_text = normalized[state_column]
        if state_text:
            if re.fullmatch(r"[A-Za-z]{2}", state_text):
                clean_state = state_text.upper()
                if clean_state != state_text:
                    report.states_normalized += 1
                normalized[state_column] = clean_state
            else:
                normalized[state_column] = ""
                report.states_filled += 1

    return normalized


def _fill_missing(
    row: dict[str, str],
    column_map: dict[str, str],
    reference: dict[str, object],
    report: ForceCleanReport,
) -> None:
    """Fill remaining blanks with the reference medians and modes."""

    phone_column = column_map.get("phone")
    if phone_column and not row[phone_column]:
        row[phone_column] = PHONE_PLACEHOLDER
        report.phones_filled += 1

    date_column = column_map.get("hire_date")
    if date_column and not row[date_column]:
        reference_date = reference["date"]
        if isinstance(reference_date, datetime):
            row[date_column] = reference_date.strftime(
                cleaning_rules.DATE_OUTPUT_FORMAT
            )
            report.dates_filled += 1

    salary_column = column_map.get("salary")
    if salary_column and not row[salary_column]:
        row[salary_column] = f"{reference['salary']:.2f}"
        report.salaries_filled += 1

    age_column = column_map.get("age")
    if age_column and not row[age_column]:
        row[age_column] = str(reference["age"])
        report.ages_filled += 1

    performance_column = column_map.get("performance_score")
    if performance_column and not row[performance_column]:
        row[performance_column] = str(reference["performance"])
        report.performance_filled += 1

    department_column = column_map.get("department")
    if department_column and not row[department_column]:
        row[department_column] = str(reference["department"])
        report.departments_filled += 1

    city_column = column_map.get("city")
    if city_column and not row[city_column]:
        row[city_column] = str(reference["city"])
        report.cities_filled += 1

    state_column = column_map.get("state")
    if state_column and not row[state_column]:
        row[state_column] = str(reference["state"])
        report.states_filled += 1


def _next_numeric_id(used_ids: set[str], current: int) -> tuple[str, int]:
    current += 1
    while str(current) in used_ids:
        current += 1
    return str(current), current


def force_clean_dataset(dataset: record_store.Dataset) -> ForceCleanResult:
    """Return a cleaned dataset, a failed dataset, and an action report."""

    report = ForceCleanReport(rows_in=len(dataset.rows))
    column_map = _column_map(dataset.columns)
    reference = _reference_values(dataset, column_map)

    normalized_rows: list[dict[str, str]] = []
    normalized_lines: list[int] = []

    for index, row in enumerate(dataset.rows):
        normalized = _normalize_row(
            row, dataset.columns, column_map, reference, report
        )
        normalized_rows.append(normalized)
        normalized_lines.append(dataset.source_lines[index])

    seen_rows: set[tuple[str, ...]] = set()
    unique_rows: list[dict[str, str]] = []
    unique_lines: list[int] = []
    for row, line in zip(normalized_rows, normalized_lines, strict=True):
        key = tuple(row.get(column, "") for column in dataset.columns)
        if key in seen_rows:
            report.duplicates_removed += 1
            continue
        seen_rows.add(key)
        unique_rows.append(row)
        unique_lines.append(line)

    email_column = column_map.get("email")
    used_emails: set[str] = set()
    if email_column is not None:
        for row in unique_rows:
            address = row.get(email_column, "")
            if address:
                row[email_column] = _unique_email(address, used_emails)

    employee_id_column = column_map.get("employee_id")
    existing_ids: set[str] = set()
    next_id = 0
    if employee_id_column is not None:
        for row in unique_rows:
            value = row.get(employee_id_column, "")
            if value.isdigit():
                existing_ids.add(value)
                next_id = max(next_id, int(value))

    used_ids: set[str] = set()
    for row in unique_rows:
        _fill_missing(row, column_map, reference, report)
        if employee_id_column is None:
            continue
        value = row.get(employee_id_column, "")
        if not value:
            value, next_id = _next_numeric_id(
                used_ids | existing_ids, next_id
            )
            row[employee_id_column] = value
            used_ids.add(value)
            report.employee_ids_generated += 1
        elif value in used_ids:
            value, next_id = _next_numeric_id(
                used_ids | existing_ids, next_id
            )
            row[employee_id_column] = value
            used_ids.add(value)
            report.employee_ids_reassigned += 1
        else:
            used_ids.add(value)

    cleaned_rows: list[dict[str, str]] = []
    cleaned_lines: list[int] = []
    failed_rows: list[dict[str, str]] = []
    failed_lines: list[int] = []

    first_column = column_map.get("first_name")
    last_column = column_map.get("last_name")
    email_column = column_map.get("email")

    for row, line in zip(unique_rows, unique_lines, strict=True):
        first_name = row.get(first_column, "") if first_column else ""
        last_name = row.get(last_column, "") if last_column else ""
        email = row.get(email_column, "") if email_column else ""
        if (not first_name or not last_name) and not email:
            failed_rows.append(row)
            failed_lines.append(line)
            continue
        cleaned_rows.append(row)
        cleaned_lines.append(line)

    def detect(rows: list[dict[str, str]], lines: list[int]):
        return cleaning_rules.detect_issues(
            rows,
            dataset.columns,
            dataset.missing_columns,
            dataset.unexpected_columns,
            lines,
        )

    cleaned_issues = detect(cleaned_rows, cleaned_lines)
    error_rows = {
        issue.row_index
        for issue in cleaned_issues
        if issue.row_index is not None
        and issue.severity == cleaning_rules.SEVERITY_ERROR
    }
    if error_rows:
        remaining_rows: list[dict[str, str]] = []
        remaining_lines: list[int] = []
        for index, (row, line) in enumerate(
            zip(cleaned_rows, cleaned_lines, strict=True)
        ):
            if index in error_rows:
                failed_rows.append(row)
                failed_lines.append(line)
            else:
                remaining_rows.append(row)
                remaining_lines.append(line)
        cleaned_rows = remaining_rows
        cleaned_lines = remaining_lines
        cleaned_issues = detect(cleaned_rows, cleaned_lines)

    report.rows_out = len(cleaned_rows)
    report.failed_rows = len(failed_rows)
    report.remaining_issues = len(cleaned_issues)

    cleaned_dataset = record_store.Dataset(
        path=dataset.path,
        columns=dataset.columns,
        rows=cleaned_rows,
        source_lines=cleaned_lines,
        blank_rows_skipped=dataset.blank_rows_skipped,
        missing_columns=dataset.missing_columns,
        unexpected_columns=dataset.unexpected_columns,
        duplicate_headers=dataset.duplicate_headers,
        extra_cell_rows=dataset.extra_cell_rows,
    )
    failed_dataset = record_store.Dataset(
        path=None,
        columns=dataset.columns,
        rows=failed_rows,
        source_lines=failed_lines,
        blank_rows_skipped=dataset.blank_rows_skipped,
        missing_columns=dataset.missing_columns,
        unexpected_columns=dataset.unexpected_columns,
        duplicate_headers=dataset.duplicate_headers,
        extra_cell_rows=dataset.extra_cell_rows,
    )
    return ForceCleanResult(cleaned_dataset, failed_dataset, report)


def main(argv: list[str] | None = None) -> int:
    """Run Force Clean from the command line."""

    args = list(sys.argv[1:] if argv is None else argv)
    input_path = Path(args[0]) if args else Path("data/employee_data_raw.csv")
    cleaned_path = (
        Path(args[1])
        if len(args) > 1
        else Path("docjar/notebin/wk10/testfiles/employee_data_cleaned.csv")
    )
    failed_path = (
        Path(args[2])
        if len(args) > 2
        else Path("docjar/notebin/wk10/testfiles/failed_records.csv")
    )

    dataset = record_store.load_csv(input_path)
    result = force_clean_dataset(dataset)
    record_store.write_cleaned_copy(result.cleaned_dataset, cleaned_path)
    record_store.write_failed_records(
        result.failed_dataset,
        set(range(len(result.failed_dataset.rows))),
        failed_path,
    )
    print(result.report.as_text())
    return 0 if result.report.remaining_issues == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
