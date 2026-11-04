"""cleaning_rules.py - CleanDesk issue model and detection rules.

Jar
CIT 244: Python II, week 10

What it does:
Defines the employee data contract, the Issue record, and the detection
functions the GUI calls. The current scaffold detects schema notes, missing
values, duplicate full rows, and duplicate employee ids. The remaining rules
in docjar/park.jones.psd.md section 3.3 are the build target.

How to use:
    from cleaning_rules import detect_issues
    issues = detect_issues(rows, columns, missing_columns, unexpected_columns)

BUILD ROLE:
Follow buildplan.md stage 2 and psd section 3.3. Add one rule at a time,
with a test in tests/test_cleaning_rules.py. Keep detection independent of
Tkinter and of record_store.

DELIVER ROLE:
This module is a code review subject. Cite the rule functions and constants
by line in the deliverable. The Issue dataclass is the evidence that every
problem is specific, classified, and optionally fixable.
"""

# version: 0.1

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from datetime import datetime

EXPECTED_COLUMNS: tuple[str, ...] = (
    "employee_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "department",
    "hire_date",
    "salary",
    "age",
    "city",
    "state",
    "performance_score",
)

# Missing values in these columns are errors. Missing values elsewhere are
# warnings, because a smaller or different CSV may legitimately omit them.
CRITICAL_COLUMNS: frozenset[str] = frozenset(
    {"employee_id", "first_name", "last_name", "email"}
)

AGE_MIN: int = 18
AGE_MAX: int = 100
PERFORMANCE_MIN: int = 1
PERFORMANCE_MAX: int = 10

# Patterns and supported formats are defined here even where the scaffold
# does not yet use them. Buildplan stage 2 implements the matching rules.
EMAIL_PATTERN: re.Pattern[str] = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
SUPPORTED_DATE_FORMATS: tuple[str, ...] = ("%Y-%m-%d", "%d-%b-%Y", "%m/%d/%Y")
DATE_OUTPUT_FORMAT: str = "%Y-%m-%d"

DEPARTMENT_CANONICAL_MAP: dict[str, str] = {
    "hr": "HR",
    "human resources": "HR",
    "humanresources": "HR",
    "sales": "Sales",
    "marketing": "Marketing",
    "mktg": "Marketing",
    "engineering": "Engineering",
    "eng": "Engineering",
    "operations": "Operations",
    "ops": "Operations",
    "customer support": "Customer Support",
    "cust support": "Customer Support",
    "legal": "Legal",
    "finance": "Finance",
    "fin": "Finance",
    "fin.": "Finance",
    "it": "IT",
    "research": "Research",
}

AMBIGUOUS_DEPARTMENT_CODES: frozenset[str] = frozenset({"m", "cs", "s", "o", "a"})

SEVERITY_ERROR: str = "error"
SEVERITY_WARNING: str = "warning"
SEVERITY_INFO: str = "info"


def normalize_column_name(name: str) -> str:
    """Match headers without case or repeated whitespace getting in the way."""

    return re.sub(r"\s+", "_", name.strip().lower())


@dataclass
class Issue:
    """One detected data problem.

    row_index is 0-based into the working rows and is None for schema notes.
    source_line is the original CSV line, where the header is line 1.
    """

    code: str
    message: str
    severity: str
    auto_fixable: bool = False
    row_index: int | None = None
    column: str | None = None
    suggested_value: str | None = None
    source_line: int | None = None


def _line_for(
    row_index: int | None, source_lines: list[int] | tuple[int, ...] | None
) -> int | None:
    """Return the original CSV line for a row index when available."""

    if row_index is None or not source_lines:
        return None
    if 0 <= row_index < len(source_lines):
        return source_lines[row_index]
    return None


def _schema_issues(
    missing_columns: list[str] | tuple[str, ...],
    unexpected_columns: list[str] | tuple[str, ...],
) -> list[Issue]:
    """Create one issue per schema difference, not one per row."""

    issues: list[Issue] = []
    for column in missing_columns:
        issues.append(
            Issue(
                code="missing_column",
                message=f"Expected column is absent: {column}",
                severity=SEVERITY_WARNING,
                column=column,
            )
        )
    for column in unexpected_columns:
        issues.append(
            Issue(
                code="unexpected_column",
                message=f"Column is outside the employee contract: {column}",
                severity=SEVERITY_WARNING,
                column=column,
            )
        )
    return issues


def _missing_value_issues(
    row: dict[str, str],
    columns: list[str],
    row_index: int,
    source_line: int | None,
) -> list[Issue]:
    """Flag blank cells. Critical columns are errors, the rest are warnings."""

    issues: list[Issue] = []
    for column in columns:
        value = row.get(column, "")
        if str(value).strip() == "":
            severity = (
                SEVERITY_ERROR
                if normalize_column_name(column) in CRITICAL_COLUMNS
                else SEVERITY_WARNING
            )
            issues.append(
                Issue(
                    code="missing_value",
                    message=f"Missing value in {column}",
                    severity=severity,
                    row_index=row_index,
                    column=column,
                    source_line=source_line,
                )
            )
    return issues


def _duplicate_issues(
    rows: list[dict[str, str]],
    columns: list[str],
    source_lines: list[int] | tuple[int, ...] | None,
) -> list[Issue]:
    """Flag identical full rows and repeated non-blank employee ids.

    The first occurrence is the reference. The scaffold does not remove a
    duplicate. The user decides per row in the GUI.
    """

    issues: list[Issue] = []
    seen_rows: set[tuple[str, ...]] = set()
    seen_ids: dict[str, int] = {}
    id_column = next(
        (
            column
            for column in columns
            if normalize_column_name(column) == "employee_id"
        ),
        None,
    )

    for row_index, row in enumerate(rows):
        source_line = _line_for(row_index, source_lines)
        row_key = tuple(str(row.get(column, "")).strip() for column in columns)

        if row_key in seen_rows:
            issues.append(
                Issue(
                    code="duplicate_row",
                    message="Identical row already appears earlier in the file",
                    severity=SEVERITY_ERROR,
                    row_index=row_index,
                    source_line=source_line,
                )
            )
            continue

        seen_rows.add(row_key)

        if id_column is None:
            continue

        employee_id = str(row.get(id_column, "")).strip()
        if not employee_id:
            continue

        if employee_id in seen_ids:
            issues.append(
                Issue(
                    code="duplicate_id",
                    message=f"Employee id {employee_id} appears earlier in the file",
                    severity=SEVERITY_ERROR,
                    row_index=row_index,
                    column=id_column,
                    source_line=source_line,
                )
            )
        else:
            seen_ids[employee_id] = row_index

    return issues


def detect_issues(
    rows: list[dict[str, str]],
    columns: list[str],
    missing_columns: list[str] | tuple[str, ...] = (),
    unexpected_columns: list[str] | tuple[str, ...] = (),
    source_lines: list[int] | tuple[int, ...] | None = None,
) -> list[Issue]:
    """Run every detection rule that is implemented in this scaffold.

    BUILD NOTE:
    The scaffold covers schema notes, missing values, duplicate rows, and
    duplicate ids. Add the remaining rules from psd section 3.3 one at a time:
    email, date, phone, salary, age, performance, department, whitespace,
    and state. Each new rule needs its own test and its own fixture count.

    Returns a flat list. Schema issues have row_index None.
    """

    issues: list[Issue] = []
    issues.extend(_schema_issues(missing_columns, unexpected_columns))

    for row_index, row in enumerate(rows):
        source_line = _line_for(row_index, source_lines)
        issues.extend(_missing_value_issues(row, columns, row_index, source_line))

    issues.extend(_duplicate_issues(rows, columns, source_lines))
    return issues


def apply_auto_fixes(
    rows: list[dict[str, str]], issues: list[Issue]
) -> tuple[list[dict[str, str]], int]:
    """Apply issues that carry a suggested value and are marked auto-fixable.

    Returns a new row list and the number of applied fixes. Detection must be
    run again after this call. The scaffold has no auto-fixable rules yet;
    stage 3 adds them.
    """

    fixed_rows = [dict(row) for row in rows]
    applied = 0

    for issue in issues:
        if not issue.auto_fixable:
            continue
        if issue.row_index is None or issue.column is None:
            continue
        if issue.suggested_value is None:
            continue
        if not 0 <= issue.row_index < len(fixed_rows):
            continue

        fixed_rows[issue.row_index][issue.column] = issue.suggested_value
        applied += 1

    return fixed_rows, applied


def uncleanable_row_indices(issues: list[Issue]) -> set[int]:
    """Return row indices that still have at least one error issue."""

    return {
        issue.row_index
        for issue in issues
        if issue.row_index is not None and issue.severity == SEVERITY_ERROR
    }


def summarize_issues(issues: list[Issue]) -> dict[str, int]:
    """Return a stable count of issues by code."""

    counts = Counter(issue.code for issue in issues)
    return dict(sorted(counts.items()))


def parse_decimal(value: str) -> Decimal | None:
    """Parse a salary-like string with $ and commas. Return None on failure.

    Kept here so the salary rule in stage 2 does not reimplement money
    parsing in the GUI or the persistence layer.
    """

    cleaned = value.replace("$", "").replace(",", "").strip()
    if cleaned == "":
        return None
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def parse_supported_date(value: str) -> tuple[datetime | None, str | None]:
    """Try the supported date formats and return (parsed, format).

    The first element is None when no format matches. A slash date that
    parses both ways is left for the stage 2 rule to flag as ambiguous.
    """

    text = value.strip()
    for date_format in SUPPORTED_DATE_FORMATS:
        try:
            return datetime.strptime(text, date_format), date_format
        except ValueError:
            continue
    return None, None
