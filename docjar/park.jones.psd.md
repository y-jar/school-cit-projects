# Product Specification Document: CleanDesk

<!-- version: 1.1 -->

<!--
MODEL INSTRUCTION
This is the product contract. Implement only what is written here.
BUILD ROLE: every rule, bound, and UI behavior in the code must trace to a
numbered section below. If a requirement is missing or contradictory, stop
and ask Jar.
DELIVER ROLE: cite section numbers in the code review and test summary.
-->

| Field | Value |
|-------|-------|
| Course / week | CIT 244: Python II, week 10 |
| Student | Park, Jones |
| Project | CleanDesk: employee data cleaning GUI |
| Document version | 1.0 |
| Date | 2026-11-03 |
| Runtime | Python 3.13, Tkinter, standard library only |
| Test runner | pytest through `shell.nix` |

## 1. Project overview

CleanDesk is a desktop application that reads a CSV, detects data problems,
shows the flagged records, lets the user correct them, searches and filters
by issue type, writes a cleaned copy, and exports records that still need
manual work to `failed_records.csv`.

The app is optimized for the professor's employee dataset but is not locked
to its exact 12 columns. It must open a clean file, a file with one
duplicate, a file with blank rows, a file with missing values, a file with
invalid emails, a file with inconsistent dates, a file with mixed salary
formats, a file with every supported problem, a file with unexpected or
missing columns, and an empty file without crashing.

The assignment text lives in `docjar/promptfromprofessor.md`. The professor
asks for a GUI that reads the data, flags records, allows correction, saves
changes, supports issue search, and exports uncleanable records. The final
delivery also includes test files, a cleaned data file, and a session PDF.

The app also has a Force Clean path. It is the automatic answer to the
boss's "fix it all" request: infer what can be inferred, normalize what can
be normalized, and send only truly unresolvable identity rows to the failed
file.

## 2. Goals and non-goals

### 2.1 Goals

- Make dirty CSV problems visible, specific, and fixable.
- Keep the original file safe. CleanDesk never overwrites it.
- Work with employee data without assuming every column is present.
- Give the user control over ambiguity: the app suggests, the user decides.
- Produce a cleaned copy and a failed-records file that can be handed to
  another person.
- Stay portable: no server, no database, no pip dependency.

### 2.2 Non-goals

- Statistical outlier detection. Only hard bounds are in scope.
- Machine learning or automatic imputation of missing values.
- Drag-and-drop file loading. Standard Tkinter has no native support.
- Editing Excel files, databases, or URLs.
- Cleaning the raw file outside the app.
- Multi-user or network operation.

## 3. Functional requirements

### 3.1 Data loading

- The user chooses a CSV with a header row through a file dialog.
- The default directory is `data/` and the default file is
  `data/employee_data_raw.csv` when present.
- The loader uses `utf-8-sig` so a byte-order mark does not corrupt the
  first header.
- A missing file, unreadable file, empty file, or header-only file produces
  a clear message. The app stays open.
- A file with duplicate header names is loaded with suffixes `_2`, `_3`,
  and the duplicates are reported.
- A data row shorter than the header is padded with empty strings.
- A data row longer than the header keeps the known columns and reports the
  extra cells. The app does not silently shift values.
- A fully blank row, including a line of only commas, is skipped and
  counted.
- Fully blank rows do not appear in the table and do not count as records.

### 3.2 Schema report

The app compares the loaded header with the known employee columns:

```
employee_id, first_name, last_name, email, phone, department, hire_date,
salary, age, city, state, performance_score
```

- A known column that is absent is reported once as `missing_column`
  (warning). Rules for that column are skipped.
- A column outside the known set is preserved, displayed, and reported once
  as `unexpected_column` (warning).
- The schema report is visible in the status area and the issue panel.
- A completely different CSV still loads, displays, searches, and exports.
  Only the employee-specific rules that have matching columns run.

### 3.3 Issue detection

Each issue has a code, message, severity (`error`, `warning`, `info`), an
auto-fixable flag, a row index, a column, a suggested value, and a source
line. Source line numbers refer to the original CSV, where the header is
line 1.

#### 3.3.1 Missing values

- A blank or whitespace-only cell in a present column is `missing_value`.
- It is an `error` for `employee_id`, `first_name`, `last_name`, and `email`.
- It is a `warning` for every other column.
- It is never auto-fixed. The app does not invent a value.

#### 3.3.2 Duplicates

- An identical full data row seen earlier is `duplicate_row` (error).
- A repeated non-blank `employee_id` with different row contents is
  `duplicate_id` (error).
- Duplicates are flagged, never silently removed.
- The user resolves each row by editing it, deleting it, or exporting it.
- The first occurrence remains the reference row.

#### 3.3.3 Email

- Valid pattern: one or more non-space characters, `@`, one or more
  non-space characters, a dot, and at least two letters.
- `nameATcompany.com` with no `@` and a valid result after replacing `AT`
  with `@` is `email_at_sign` (warning, auto-fixable).
- Any value that still fails the pattern is `invalid_email` (error).
- Blank email is handled by the missing-value rule.

#### 3.3.4 Dates

Supported formats:

```
%Y-%m-%d   ISO, no issue
%d-%b-%Y   e.g. 22-Feb-2018
%m/%d/%Y   e.g. 04/25/2020
```

- A non-ISO value that parses is `date_format` (warning, auto-fixable to
  `YYYY-MM-DD`).
- A slash date where the first and second parts are both 12 or less is
  `ambiguous_date` (error). The app does not guess day-first or month-first.
- A value that parses in no supported format is `invalid_date` (error).
- Blank dates are handled by the missing-value rule.

#### 3.3.5 Phone

- A phone with exactly 10 digits is normalized to `(123) 456-7890`.
- A non-canonical but 10-digit value is `phone_format` (warning,
  auto-fixable).
- A value without exactly 10 digits is `invalid_phone` (error).
- Blank phones are handled by the missing-value rule.

#### 3.3.6 Salary

- A value containing `$`, commas, or surrounding spaces is `salary_format`
  (warning, auto-fixable to a plain decimal string).
- The parsed value uses `Decimal`, never float.
- A value that is not a decimal number is `invalid_salary` (error).
- A value below zero is `negative_salary` (error).
- Blank salary is handled by the missing-value rule.

#### 3.3.7 Age and performance

- Age must be an integer from 18 to 100 inclusive.
- A non-integer age is `invalid_age` (error).
- An out-of-range age is `age_out_of_range` (error).
- Performance must be an integer from 1 to 10 inclusive.
- A non-integer performance is `invalid_performance` (error).
- An out-of-range performance is `performance_out_of_range` (error).
- No statistical outlier rule is applied.

#### 3.3.8 Department

Clear variants are normalized to one canonical spelling:

```
hr, human resources, humanresources -> HR
sales -> Sales
marketing, mktg -> Marketing
engineering, eng -> Engineering
operations, ops -> Operations
customer support, cust support -> Customer Support
legal -> Legal
finance, fin, fin. -> Finance
it -> IT
research -> Research
```

- A known variant with a different spelling is `department_format` (info,
  auto-fixable to the canonical value).
- A value that is not in the map is `unknown_department` (warning), because
  other datasets may use other department names.
- The short codes `m`, `cs`, `s`, `o`, and `a` are ambiguous and are
  `ambiguous_department` (error). They are never guessed.
- Blank department is handled by the missing-value rule.

#### 3.3.9 Text fields

- Leading or trailing whitespace in `first_name`, `last_name`, `city`, or
  `state` is `whitespace` (info, auto-fixable by stripping).
- A whitespace-only value is a missing value, not a whitespace fix.
- A state that is not two letters is `invalid_state` (warning).
- A lowercase two-letter state is `state_format` (info, auto-fixable to
  uppercase).

### 3.4 Auto-fix

- The user may run Auto-fix Safe Issues.
- Only issues marked auto-fixable with a suggested value are changed.
- Duplicates, missing values, invalid emails, invalid dates, invalid
  phones, invalid salaries, negative salaries, invalid ages, out-of-range
  ages, invalid performance, out-of-range performance, and ambiguous
  departments are never auto-fixed.
- After a fix, detection runs again and the counts update.
- The app reports how many fixes were applied.

### 3.5 Correction

- Double-clicking a cell opens an edit prompt with the current value.
- An edit updates the in-memory working row and re-runs detection.
- Deleting a row requires confirmation.
- The app never writes a correction to the original file.

### 3.6 Search and filter

- Free-text search matches any cell, case-insensitive.
- The filter dropdown includes:
  - All rows
  - All flagged rows
  - Duplicates
  - Missing values
  - Invalid emails
  - Date issues
  - Salary issues
  - Out of range
  - Schema
- Search and filter combine. Clearing the search restores the filter result.
- Double-clicking an issue selects and scrolls to its row.

### 3.7 Saving and export

- Save Cleaned Copy asks for a path.
- The default path is `<original>_cleaned.csv`.
- The writer refuses to write to the original path.
- The cleaned copy keeps the loaded column order and all working rows.
- Export Failed Rows writes every row that still has at least one `error`
  issue.
- The failed file default is `failed_records.csv` beside the cleaned copy.
- The failed file keeps the same header order.
- If no rows qualify, the app shows a message and writes nothing.
- The professor's requested "save changes to the original file" is
  intentionally not followed. Jar chose cleaned-copy-only for data safety.
  The deliverable must state this deviation and the reason.

### 3.8 Force Clean

Force Clean is the automatic path that fixes the whole employee file. It
runs from the GUI button and from `python3 force_clean.py`.

- Names: infer missing first or last name from the email local part. Split
  on `.`, `_`, or `-`, strip trailing digits, and title-case the parts.
- Email: infer `first.last@company.com` from names. Lowercase the result.
  If the address collides, add `2`, `3`, and so on.
- Identity: a row with no usable first name, no usable last name, and no
  usable email goes to `failed_records.csv`.
- Duplicates: remove exact duplicate normalized rows before filling
  missing values. Keep the first copy.
- Duplicate ids: if two different rows share an id, keep both and assign the
  later row a new numeric id after the current maximum.
- Missing ids: generate the next numeric id.
- Phone: normalize 10 digits to `(123) 456-7890`. Missing or invalid phones
  become `(000) 000-0000`.
- Dates: normalize to ISO. Ambiguous slash dates use MM/DD/YYYY. Missing or
  invalid dates use the median parsed date.
- Salary: strip `$` and commas. Missing, invalid, or negative values use the
  median salary.
- Age: missing or invalid values use the median. Values below 18 or above
  100 are clamped.
- Performance: missing or invalid values use the median. Values outside 1
  to 10 are clamped.
- Department: use the canonical map. Unknown or ambiguous values use the
  most common department and the substitution is counted.
- City and state: missing values use the mode. State is uppercased.
- Text: trim whitespace, title-case names and city, lowercase email.
- Report: every action is counted in `ForceCleanReport`.
- Safety: Force Clean writes new files and never overwrites the raw input.
- Final check: after the fills, any row that still has an `error` issue is
  moved to the failed dataset. The cleaned dataset must have 0 row issues.

The raw file result is 1,050 rows in, 14 duplicates removed, 5 unresolved
rows failed, 1,031 cleaned rows out, and 0 remaining issues.

## 4. Data model

### 4.1 Dataset

```
Dataset
  path: Path | None
  columns: list[str]
  rows: list[dict[str, str]]
  source_lines: list[int]
  blank_rows_skipped: int
  missing_columns: list[str]
  unexpected_columns: list[str]
  duplicate_headers: list[str]
  extra_cell_rows: dict[int, list[str]]
```

- `rows` holds one dict per non-blank data row.
- `source_lines` is parallel to `rows` and points to the original CSV line.
- `extra_cell_rows` maps a source line to the cells beyond the header.

### 4.2 Issue

```
Issue
  code: str
  message: str
  severity: "error" | "warning" | "info"
  auto_fixable: bool
  row_index: int | None
  column: str | None
  suggested_value: str | None
  source_line: int | None
```

- Schema issues have no row index.
- `error` means the row is a failed-records candidate.
- `warning` means the user should review it.
- `info` means the issue has a safe automatic fix.

### 4.3 Issue codes

```
missing_value, duplicate_row, duplicate_id,
email_at_sign, invalid_email,
date_format, ambiguous_date, invalid_date,
phone_format, invalid_phone,
salary_format, invalid_salary, negative_salary,
invalid_age, age_out_of_range,
invalid_performance, performance_out_of_range,
department_format, ambiguous_department, unknown_department,
whitespace, invalid_state, state_format,
missing_column, unexpected_column
```

### 4.4 ForceCleanReport

```
ForceCleanReport
  rows_in, rows_out, failed_rows
  duplicates_removed
  names_inferred, emails_inferred, emails_normalized
  phones_normalized, phones_replaced, phones_filled
  dates_normalized, ambiguous_dates_resolved, dates_filled
  salaries_normalized, salaries_filled
  ages_filled, ages_clamped
  performance_filled, performance_clamped
  departments_normalized, departments_filled
  cities_normalized, cities_filled
  states_normalized, states_filled
  whitespace_trimmed
  employee_ids_generated, employee_ids_reassigned
  remaining_issues
```

The report is printed by the CLI and summarized in the GUI status bar.

## 5. User interface

### 5.1 Layout

- Window title: `CleanDesk - Employee Data Cleaner`.
- Top bar: Open CSV, Auto-fix Safe Issues, Force Clean All, Save Cleaned
  Copy, Export Failed Rows, Delete Selected Row, search entry, issue filter.
- Schema line under the top bar: row count, column count, missing columns,
  unexpected columns, skipped blank rows.
- Main area: spreadsheet-style table with vertical and horizontal scroll.
- Issue panel below the table: source line, column, code, message, severity.
- Status bar: file path, row count, total issues, error count, warning count.

### 5.2 Table behavior

- Columns are rebuilt from the loaded header.
- Rows with an `error` issue use a red background tag.
- Rows with only warnings use an amber background tag.
- Clean rows use the default background.
- Row item ids are the 0-based data index so an issue can select its row.
- Double-click edits a cell.
- Delete Selected Row removes the row from the working set after
  confirmation.

### 5.3 Issue panel behavior

- Lists every issue, including rows filtered out of the table.
- Double-clicking an issue clears search and filter, selects the row, and
  scrolls it into view.
- Schema issues appear with no source line.

### 5.4 Empty and error states

- On first launch, the table is empty and the app says how to open a file.
- An empty file shows a message and leaves the previous data untouched.
- A malformed file shows a message and leaves the previous data untouched.
- A missing Tkinter module prints the `nix-shell` instruction from the entry
  point.

## 6. System architecture

### 6.1 Stack

- Language: Python 3.13.
- GUI: Tkinter and ttk from the standard library.
- CSV: built-in `csv` module.
- Numeric parse: `Decimal`.
- Dates: `datetime`.
- Tests: pytest, supplied by `shell.nix`.
- No web server, no database, no third-party packages.

### 6.2 Modules

| Module | Responsibility |
|--------|----------------|
| `record_store.py` | load CSV, schema report, write cleaned copy, write failed rows |
| `cleaning_rules.py` | constants, `Issue`, detection, auto-fix, summaries |
| `gui_app.py` | Tkinter widgets, callbacks, table, issue panel, search |
| `park.jones.cleandesk.py` | thin entry point |

The GUI calls the domain and persistence modules. The domain never imports
Tkinter. Persistence does not contain cleaning rules.

### 6.3 Data flow

```
file dialog -> record_store.load_csv -> Dataset
Dataset -> cleaning_rules.detect_issues -> list[Issue]
Dataset + issues -> gui_app table and issue panel
user edit or auto-fix -> updated rows -> detect_issues again
Save Cleaned Copy -> record_store.write_cleaned_copy
Export Failed Rows -> record_store.write_failed_records
```

## 7. Verification and validation

### 7.1 Fixture contract

The exact fixture files and expected counts are in `buildplan.md` stage 9
and `tests/fixtures/README.md`. Tests assert counts, not impressions.

### 7.2 Required test cases

1. A perfectly clean file produces 0 issues.
2. A file with one duplicate produces 1 `duplicate_row`.
3. A file with blank lines and a comma-only row reports the skipped count.
4. A file with missing values reports the correct error and warning count.
5. A file with invalid emails reports `email_at_sign` and `invalid_email`.
6. A file with inconsistent dates reports format, ambiguous, and invalid
   dates separately.
7. A file with mixed salary formats reports format, negative, and invalid
   salary.
8. A file with every supported problem reports exact per-code counts.
9. A file with missing and unexpected columns reports schema notes and does
   not crash.
10. An empty file raises `DataLoadError` and the GUI shows a message.
11. `force_clean_cases.csv` exercises inference, duplicate removal, missing
    phone, medians, clamps, ambiguous dates, and duplicate id reassignment
    with exact report counts.

### 7.3 Baseline checks on the real file

- 1,050 data rows, 12 columns.
- 1,036 unique employee ids.
- 14 duplicate ids and 14 duplicate full rows.
- 381 blank cells: 65 first name, 63 last name, 43 email, 56 phone,
  16 hire date, 47 salary, 40 age, 51 performance score.
- 40 malformed emails with `AT`.
- 83 non-ISO dates among 951 ISO dates.
- 37 salaries with `$` and 37 with commas.
- 41 ages outside 18 to 100.
- 23 raw department spellings.
- 43 names with extra whitespace.

These numbers were computed during scaffold review from the raw CSV. The
app must reproduce them. Do not copy the numbers into the deliverable
without a real run.

Force Clean must produce 1,031 cleaned rows, 5 failed rows, 14 duplicates
removed, and 0 remaining issues. The report counts are pinned in
`tests/test_force_clean.py`.

### 7.4 Manual checks

- The window opens and the empty state is readable.
- The raw file loads and all columns are visible.
- A red error row and an amber warning row are visually distinct.
- Editing a cell updates the issue panel.
- Deleting a row asks first.
- Save Cleaned Copy refuses the original path.
- Export Failed Rows writes only unresolved error rows.
- Force Clean All reports the expected counts and leaves 0 issues.
- The cleaned copy and failed file open in a spreadsheet.

## 8. Risks and limitations

- Standard Tkinter has no drag-and-drop. File loading uses a dialog.
- CleanDesk is CSV-only. Excel files must be exported to CSV first.
- Generic CSVs are displayed and searchable, but employee-specific cleaning
  rules only run on matching columns.
- Manual mode flags ambiguous dates and department codes instead of
  guessing.
- Force Clean resolves ambiguous slash dates as MM/DD/YYYY and fills
  unknown departments with the mode.
- Force Clean invents values: medians, modes, inferred names and emails,
  and phone placeholders. The report exposes every count.
- The original file is never overwritten. This is a deliberate deviation
  from the assignment wording, chosen for data safety.
- Very large CSVs are loaded fully into memory. A streaming model is out of
  scope for this assignment.
- The app does not detect statistical outliers, only hard bounds.
