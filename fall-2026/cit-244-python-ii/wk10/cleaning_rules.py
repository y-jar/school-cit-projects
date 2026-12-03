"""cleaning_rules.py - CleanDesk issue model and detection rules.

Jar
CIT 244: Python II, week 10

What it does:
Defines the employee data contract, the Issue record, and every detection
rule the GUI calls: schema notes, missing values, duplicates, email, dates,
phones, salary, age, performance, department, whitespace, and state.

How to use:
    from cleaning_rules import detect_issues
    issues = detect_issues(rows, columns, missing_columns, unexpected_columns)

BUILD ROLE:
Follow buildplan.md stage 2 and psd section 3.3. Keep detection independent
of Tkinter and of record_store. Each rule has a test in
tests/test_cleaning_rules.py and an auto-fix path where the psd allows one.

DELIVER ROLE:
This module is a code review subject. Cite the rule functions and constants
by line in the deliverable. The Issue dataclass is the evidence that every
problem is specific, classified, and optionally fixable.
"""

# version: 0.2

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


def _find_column(columns: list[str], target: str) -> str | None:
    """Return the real header that matches a canonical column name."""

    for column in columns:
        if normalize_column_name(column) == target:
            return column
    return None


def _row_issue(
    code: str,
    message: str,
    severity: str,
    row_index: int,
    column: str,
    source_line: int | None,
    *,
    auto_fixable: bool = False,
    suggested_value: str | None = None,
) -> Issue:
    """Build a row-level issue with the shared fields already set."""

    return Issue(
        code=code,
        message=message,
        severity=severity,
        auto_fixable=auto_fixable,
        row_index=row_index,
        column=column,
        suggested_value=suggested_value,
        source_line=source_line,
    )


def _email_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Validate email and repair the common AT-instead-of-@ typo."""

    text = str(value).strip()
    if text == "":
        return []

    if "AT" in text and "@" not in text:
        candidate = text.replace("AT", "@")
        if EMAIL_PATTERN.fullmatch(candidate):
            return [
                _row_issue(
                    "email_at_sign",
                    "Email uses AT instead of @",
                    SEVERITY_WARNING,
                    row_index,
                    column,
                    source_line,
                    auto_fixable=True,
                    suggested_value=candidate,
                )
            ]

    if not EMAIL_PATTERN.fullmatch(text):
        return [
            _row_issue(
                "invalid_email",
                "Email does not match the expected pattern",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    return []


def _is_ambiguous_slash_date(value: str) -> bool:
    """Return True when month and day could both be valid in a slash date."""

    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value.strip())
    if match is None:
        return False
    first = int(match.group(1))
    second = int(match.group(2))
    return first <= 12 and second <= 12


def _date_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Parse supported dates, rewrite safe formats, and flag ambiguity."""

    text = str(value).strip()
    if text == "":
        return []

    parsed, date_format = parse_supported_date(text)
    if parsed is None:
        return [
            _row_issue(
                "invalid_date",
                "Date does not match a supported format",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    if date_format == DATE_OUTPUT_FORMAT:
        return []

    if _is_ambiguous_slash_date(text):
        return [
            _row_issue(
                "ambiguous_date",
                "Slash date is ambiguous; confirm day and month",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    suggested = parsed.strftime(DATE_OUTPUT_FORMAT)
    return [
        _row_issue(
            "date_format",
            f"Date is not ISO; suggested {suggested}",
            SEVERITY_WARNING,
            row_index,
            column,
            source_line,
            auto_fixable=True,
            suggested_value=suggested,
        )
    ]


def _phone_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Normalize a 10-digit phone and reject any other digit count."""

    text = str(value).strip()
    if text == "":
        return []

    digits = re.sub(r"\D", "", text)
    if len(digits) != 10:
        return [
            _row_issue(
                "invalid_phone",
                "Phone does not contain exactly 10 digits",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    canonical = f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    if text != canonical:
        return [
            _row_issue(
                "phone_format",
                f"Phone is not canonical; suggested {canonical}",
                SEVERITY_WARNING,
                row_index,
                column,
                source_line,
                auto_fixable=True,
                suggested_value=canonical,
            )
        ]

    return []


def _salary_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Parse money with Decimal, strip formatting, and reject negatives."""

    text = str(value).strip()
    if text == "":
        return []

    amount = parse_decimal(text)
    if amount is None:
        return [
            _row_issue(
                "invalid_salary",
                "Salary is not a decimal number",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    issues: list[Issue] = []
    cleaned = text.replace("$", "").replace(",", "").strip()
    if text != cleaned:
        issues.append(
            _row_issue(
                "salary_format",
                "Salary contains $, commas, or spaces",
                SEVERITY_WARNING,
                row_index,
                column,
                source_line,
                auto_fixable=True,
                suggested_value=cleaned,
            )
        )

    if amount < 0:
        issues.append(
            _row_issue(
                "negative_salary",
                "Salary is below zero",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        )

    return issues


def _age_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Require an integer age inside the hard bounds."""

    text = str(value).strip()
    if text == "":
        return []

    try:
        age = int(text)
    except ValueError:
        return [
            _row_issue(
                "invalid_age",
                "Age is not an integer",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    if age < AGE_MIN or age > AGE_MAX:
        return [
            _row_issue(
                "age_out_of_range",
                f"Age is outside {AGE_MIN} to {AGE_MAX}",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    return []


def _performance_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Require an integer performance score inside the hard bounds."""

    text = str(value).strip()
    if text == "":
        return []

    try:
        score = int(text)
    except ValueError:
        return [
            _row_issue(
                "invalid_performance",
                "Performance score is not an integer",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    if score < PERFORMANCE_MIN or score > PERFORMANCE_MAX:
        return [
            _row_issue(
                "performance_out_of_range",
                f"Performance score is outside "
                f"{PERFORMANCE_MIN} to {PERFORMANCE_MAX}",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    return []


def _department_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Canonicalize clear department variants and flag ambiguous codes."""

    text = str(value).strip()
    if text == "":
        return []

    key = re.sub(r"\s+", " ", text.lower())
    if key in AMBIGUOUS_DEPARTMENT_CODES:
        return [
            _row_issue(
                "ambiguous_department",
                "Department code is ambiguous; choose the full name",
                SEVERITY_ERROR,
                row_index,
                column,
                source_line,
            )
        ]

    canonical = DEPARTMENT_CANONICAL_MAP.get(key)
    if canonical is None:
        return [
            _row_issue(
                "unknown_department",
                "Department is not in the known map",
                SEVERITY_WARNING,
                row_index,
                column,
                source_line,
            )
        ]

    if text != canonical:
        return [
            _row_issue(
                "department_format",
                f"Department spelling differs from {canonical}",
                SEVERITY_INFO,
                row_index,
                column,
                source_line,
                auto_fixable=True,
                suggested_value=canonical,
            )
        ]

    return []


def _state_issues(
    value: str, column: str, row_index: int, source_line: int | None
) -> list[Issue]:
    """Require a two-letter state and normalize its case."""

    text = str(value).strip()
    if text == "":
        return []

    if re.fullmatch(r"[A-Za-z]{2}", text) is None:
        return [
            _row_issue(
                "invalid_state",
                "State is not two letters",
                SEVERITY_WARNING,
                row_index,
                column,
                source_line,
            )
        ]

    if text != text.upper():
        return [
            _row_issue(
                "state_format",
                "State is not uppercase",
                SEVERITY_INFO,
                row_index,
                column,
                source_line,
                auto_fixable=True,
                suggested_value=text.upper(),
            )
        ]

    return []


def _whitespace_issues(
    row: dict[str, str],
    columns: list[str],
    row_index: int,
    source_line: int | None,
) -> list[Issue]:
    """Flag leading or trailing whitespace in the named text fields."""

    issues: list[Issue] = []
    for target in ("first_name", "last_name", "city", "state"):
        column = _find_column(columns, target)
        if column is None:
            continue
        text = str(row.get(column, ""))
        if text.strip() == "":
            continue
        if text != text.strip():
            issues.append(
                _row_issue(
                    "whitespace",
                    f"Leading or trailing whitespace in {column}",
                    SEVERITY_INFO,
                    row_index,
                    column,
                    source_line,
                    auto_fixable=True,
                    suggested_value=text.strip(),
                )
            )
    return issues


def _row_rule_issues(
    row: dict[str, str],
    columns: list[str],
    row_index: int,
    source_line: int | None,
) -> list[Issue]:
    """Run every field rule that has a matching column in this file."""

    issues: list[Issue] = []

    email_column = _find_column(columns, "email")
    if email_column is not None:
        issues.extend(
            _email_issues(
                row.get(email_column, ""), email_column, row_index, source_line
            )
        )

    date_column = _find_column(columns, "hire_date")
    if date_column is not None:
        issues.extend(
            _date_issues(
                row.get(date_column, ""), date_column, row_index, source_line
            )
        )

    phone_column = _find_column(columns, "phone")
    if phone_column is not None:
        issues.extend(
            _phone_issues(
                row.get(phone_column, ""), phone_column, row_index, source_line
            )
        )

    salary_column = _find_column(columns, "salary")
    if salary_column is not None:
        issues.extend(
            _salary_issues(
                row.get(salary_column, ""), salary_column, row_index, source_line
            )
        )

    age_column = _find_column(columns, "age")
    if age_column is not None:
        issues.extend(
            _age_issues(
                row.get(age_column, ""), age_column, row_index, source_line
            )
        )

    performance_column = _find_column(columns, "performance_score")
    if performance_column is not None:
        issues.extend(
            _performance_issues(
                row.get(performance_column, ""),
                performance_column,
                row_index,
                source_line,
            )
        )

    department_column = _find_column(columns, "department")
    if department_column is not None:
        issues.extend(
            _department_issues(
                row.get(department_column, ""),
                department_column,
                row_index,
                source_line,
            )
        )

    state_column = _find_column(columns, "state")
    if state_column is not None:
        issues.extend(
            _state_issues(
                row.get(state_column, ""), state_column, row_index, source_line
            )
        )

    issues.extend(_whitespace_issues(row, columns, row_index, source_line))
    return issues


def detect_issues(
    rows: list[dict[str, str]],
    columns: list[str],
    missing_columns: list[str] | tuple[str, ...] = (),
    unexpected_columns: list[str] | tuple[str, ...] = (),
    source_lines: list[int] | tuple[int, ...] | None = None,
) -> list[Issue]:
    """Run every detection rule from psd section 3.3.

    Returns a flat list. Schema issues have row_index None. Duplicate rows
    are still checked by the field rules, so a duplicate can also carry a
    bad email or date.
    """

    issues: list[Issue] = []
    issues.extend(_schema_issues(missing_columns, unexpected_columns))

    for row_index, row in enumerate(rows):
        source_line = _line_for(row_index, source_lines)
        issues.extend(_missing_value_issues(row, columns, row_index, source_line))
        issues.extend(_row_rule_issues(row, columns, row_index, source_line))

    issues.extend(_duplicate_issues(rows, columns, source_lines))
    return issues


def apply_auto_fixes(
    rows: list[dict[str, str]], issues: list[Issue]
) -> tuple[list[dict[str, str]], int]:
    """Apply issues that carry a suggested value and are marked auto-fixable.

    Returns a new row list and the number of applied fixes. Detection must be
    run again after this call. Only the safe rules from psd section 3.4 may
    set auto_fixable.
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
