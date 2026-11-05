# build plan - CleanDesk (CIT 244 wk10)

<!-- version: 1.4 -->

<!--
MODEL INSTRUCTION
This is the stage order. Do not skip stages and do not combine stages into
one prompt. Each stage names the files you may touch, the behavior to add,
and the checks that prove the stage is done.
BUILD ROLE: the implementation contract between Jar and the model.
DELIVER ROLE: the timeline quoted in the write-up appendix.
-->

## Locked decisions

These are Jar's decisions, not model suggestions. If a later prompt conflicts,
stop and ask Jar.

- Project root: `wk10/`. `assignmentbin/` is read-only input.
- App name: CleanDesk. Deliverable basename: `park.jones.cleandeskwk10`.
- Runtime: Python standard library only, Tkinter for the GUI, built-in
  `csv` for files.
- Environment: `shell.nix` supplies Python with `tkinter` and `pytest`. The
  host Python has no `_tkinter`, so a plain venv will not run the GUI.
- Saving: CleanDesk writes a cleaned copy only. It never overwrites the
  original raw CSV.
- Duplicates: manual mode flags them. Force Clean keeps the first exact
  duplicate and drops later copies. Different rows with the same id keep
  both and the later row gets a new id.
- Departments: normalize clear variants through a known map. Ambiguous
  short codes such as `M` stay flagged in manual mode and fall back to the
  mode in Force Clean.
- Outliers: hard bounds only. Age 18 to 100, performance 1 to 10, salary
  non-negative. Force Clean clamps age and performance and fills bad salary
  with the median.
- Force Clean: infer names and emails from each other, fill numeric gaps
  with medians and categories with modes, use `(000) 000-0000` for missing
  phones, resolve ambiguous dates as MM/DD/YYYY, and send rows with no
  usable name and no email to `failed_records.csv`.
- Search: issue-type filter, free-text search across all cells, and a
  duplicate view.
- Test data: small AI-generated fixtures with exact, documented issue
  counts, plus the real raw CSV as a baseline.
- Generic CSV: the app must load and display most comma-separated datasets.
  Employee-specific rules run only when their columns exist.

## Current progress (2026-11-03)

- Stage 1: green. `record_store.py` loads the raw file, reports schema
  differences, skips blank rows, and refuses to overwrite the source.
- Stage 2: green. `cleaning_rules.py` implements every psd section 3.3 rule.
- Stage 3: green. Safe auto-fix is wired and tested.
- Stage 9: green. Ten fixtures and exact-count tests are in place.
- v0.3.1: GUI stability fix. Close handler, root-alive dialog guards,
  status-bar auto-fix feedback, per-row issue cache, and idempotence test.
- v0.4: Force Clean green. `force_clean.py` produces 1,031 cleaned rows,
  5 failed rows, and 0 remaining issues from the raw file.
- Test baseline: 64 passed.
- Next: stage 11 packaging and the refreshed PDF.

Do not redo stages 1 to 3, stage 9, or Force Clean. Read the current code
and tests first.

## Environment facts already checked

- Host `python3` is 3.13.17 and has no `_tkinter`.
- `nixpkgs#python3Packages.tkinter` evaluates to 3.13.17 on this machine.
- `data/employee_data_raw.csv` is a copy of the professor's input:
  1,050 data rows, 12 columns, 1,036 unique employee ids, 14 duplicate ids
  and 14 duplicate full rows, 381 blank cells.
- No `.git` exists in `wk10/` yet. Do not run `git init` unless Jar asks.

## PRE-STEP: environment and repo

1. Read `STANDARDS.md`, `AIREADTHIS.md`, `AGENTS.md`, this file, and
   `docjar/park.jones.psd.md`.
2. Run the environment check:
   ```bash
   nix-shell --run 'python3 -c "import tkinter, pytest; print(tkinter.TkVersion, pytest.__version__)"'
   ```
3. Confirm the raw data exists:
   ```bash
   wc -l data/employee_data_raw.csv
   ```
4. **Done when:** the Tkinter version prints, pytest imports, and the raw CSV
   is present. Do not start a data rule until this passes.

## Stage 1: data access and schema report

Files: `record_store.py`, `tests/test_record_store.py`.

Implement or verify:

1. `load_csv(path)` returns a `Dataset` with columns, rows, source line
   numbers, skipped blank row count, missing known columns, unexpected
   columns, duplicate headers, and extra-cell rows.
2. Empty file, header-only file, missing file, and unreadable file produce
   `DataLoadError` with a message a GUI can show.
3. Duplicate headers are disambiguated as `name_2`, `name_3`, and reported.
4. Short rows are padded with empty strings. Long rows keep the known
   columns and report the extra cells, without crashing.
5. Fully blank rows are skipped and counted. A row of only commas is blank.
6. `write_cleaned_copy(dataset, output_path)` refuses to write to the
   original path. `write_failed_records(...)` writes only the selected rows.
7. `suggest_cleaned_path(...)` returns `<stem>_cleaned.csv`.

**Done when:**
```bash
nix-shell --run 'python3 -m pytest tests/test_record_store.py -v'
```
passes. At minimum: 1,050 rows from the real file, empty file error, blank
row skip, schema mismatch report, and write-safety test.

## Stage 2: issue model and detection rules

Files: `cleaning_rules.py`, `tests/test_cleaning_rules.py`.

Start from the scaffold `Issue` dataclass and `detect_issues()` function.
Every issue carries: code, message, severity (`error`, `warning`, `info`),
auto-fixable flag, row index, column, suggested value, and source line.

Implement these rules. Each rule gets at least one test.

| Rule | Code | Severity | Auto-fix |
|------|------|----------|----------|
| Blank cell in a present column | `missing_value` | error for `employee_id`, `first_name`, `last_name`, `email`; warning otherwise | no |
| Identical full row seen earlier | `duplicate_row` | error | no |
| Same non-blank `employee_id` seen earlier, different row | `duplicate_id` | error | no |
| Email with `AT` instead of `@` and otherwise valid | `email_at_sign` | warning | yes, replace `AT` with `@` |
| Email that still fails the pattern | `invalid_email` | error | no |
| Date parses in a known non-ISO format | `date_format` | warning | yes, rewrite as `YYYY-MM-DD` |
| Slash date where day and month are both 12 or less | `ambiguous_date` | error | no |
| Date that parses in no supported format | `invalid_date` | error | no |
| Phone with exactly 10 digits but non-canonical format | `phone_format` | warning | yes, rewrite as `(123) 456-7890` |
| Phone without exactly 10 digits | `invalid_phone` | error | no |
| Salary with `$`, commas, or surrounding spaces | `salary_format` | warning | yes, strip to plain decimal |
| Salary that is not a decimal number | `invalid_salary` | error | no |
| Salary below zero | `negative_salary` | error | no |
| Age that is not an integer | `invalid_age` | error | no |
| Age outside 18 to 100 | `age_out_of_range` | error | no |
| Performance not an integer | `invalid_performance` | error | no |
| Performance outside 1 to 10 | `performance_out_of_range` | error | no |
| Department is a known variant with different spelling | `department_format` | info | yes, canonical value |
| Department is an ambiguous short code | `ambiguous_department` | error | no |
| Department is not in the known map and not ambiguous | `unknown_department` | warning | no |
| Leading or trailing whitespace in a text field | `whitespace` | info | yes, strip |
| State is not two letters | `invalid_state` | warning | no |
| State is lowercase two letters | `state_format` | info | yes, uppercase |
| Known column absent | `missing_column` | warning | no |
| Extra column present | `unexpected_column` | warning | no |

Department canonical map:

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

Ambiguous codes that stay flagged: `m`, `cs`, `s`, `o`, `a`.

Date formats to support:

```
%Y-%m-%d   ISO, no issue
%d-%b-%Y   e.g. 22-Feb-2018
%m/%d/%Y   e.g. 04/25/2020
```

Slash dates with both parts at 12 or less are ambiguous and must not be
guessed. `01/02/2020` is flagged, not rewritten.

**Done when:** every rule in the table has a test with a known positive and
a clean negative case, and `detect_issues()` returns counts that match the
fixture files in stage 9.

## Stage 3: auto-fix and issue summary

Files: `cleaning_rules.py`, `tests/test_cleaning_rules.py`.

1. `apply_auto_fixes(rows, issues)` returns a new row list and the number of
   applied fixes. Only issues marked auto-fixable with a suggested value
   and a row index may change.
2. Re-run detection after applying fixes. A fixed issue must disappear.
3. `uncleanable_row_indices(issues)` returns the rows that still have at
   least one `error` issue.
4. `summarize_issues(issues)` returns a stable count by code.

**Done when:** `$53,176.67` becomes `53176.67`, `deborah.hallATcompany.com`
becomes `deborah.hall@company.com`, `22-Feb-2018` becomes `2018-02-22`,
`8923132465` becomes `(892) 313-2465`, `hr` becomes `HR`, and `M` stays
flagged.

## Stage 4: Tkinter shell

Files: `gui_app.py`, `park.jones.cleandesk.py`.

1. The window opens with a top bar, table area, issue panel, and status bar.
2. The top bar has Open CSV, Auto-fix Safe Issues, Save Cleaned Copy,
   Export Failed Rows, Delete Selected Row, a search entry, and an issue
   filter.
3. The empty state says how to open a file. No traceback on first launch.
4. The entry point stays thin and prints a helpful message if Tkinter is
   missing:
   ```text
   Tkinter is not available in this Python. Run inside nix-shell.
   ```

**Done when:**
```bash
nix-shell --run 'python3 park.jones.cleandesk.py'
```
opens the window. Screenshot it as `01-empty.png`.

## Stage 5: table and issue panel

Files: `gui_app.py`.

1. Loading `data/employee_data_raw.csv` displays all 12 columns and 1,050
   rows.
2. Rows with an `error` issue are tagged red. Rows with only warnings are
   tagged amber.
3. The issue panel lists source line, column, code, message, and severity.
4. Double-clicking an issue selects its row and scrolls it into view.
5. The status bar shows file path, row count, issue count, and schema notes.

**Done when:** the raw file loads and the panel reports the detection rule
counts. Screenshot as `02-loaded.png`.

## Stage 6: correction and cleaned-copy save

Files: `gui_app.py`, `record_store.py`.

1. Double-click a cell to edit it. Empty input is allowed only if the user
   confirms; otherwise the old value stays.
2. After an edit, re-run detection and refresh tags and counts.
3. Delete Selected Row asks for confirmation, removes the row from the
   in-memory working set, and re-runs detection.
4. Save Cleaned Copy asks for a path, defaults to
   `<original>_cleaned.csv`, and refuses to write the original path.
5. The original file's bytes do not change.

**Done when:** edit a bad email, save a cleaned copy, reopen the cleaned
copy, and the fix is present. Screenshot as `03-edited.png`.

## Stage 7: search and filter

Files: `gui_app.py`.

1. Free-text search matches any cell, case-insensitive.
2. The filter dropdown includes All rows, All flagged rows, Duplicates,
   Missing values, Invalid emails, Date issues, Salary issues, Out of range,
   and Schema.
3. Search and filter combine.
4. Clearing the search restores the previous filtered set.

**Done when:** search for `Lexington`-style text in the employee file
(for example `Jennifer`), filter to Duplicates, and screenshot the result
as `04-filtered.png`.

## Stage 8: failed-records export

Files: `gui_app.py`, `record_store.py`.

1. Export Failed Rows writes every row with at least one remaining `error`
   issue to a chosen path, default `failed_records.csv`.
2. The file keeps the same header order as the working data.
3. If no rows qualify, show a message and write nothing.
4. The export never includes a row whose errors were all fixed.

**Done when:** a fixture with one unfixable row exports one data row plus
header. Screenshot as `05-failed-export.png`.

## Stage 9: fixtures and full test suite

Files: `tests/fixtures/*.csv`, `tests/fixtures/README.md`,
`tests/test_cleaning_rules.py`, `tests/test_record_store.py`.

Create these fixtures with exactly these properties. The counts are the
contract; tests assert them.

| Fixture | Contents | Expected result |
|---------|----------|-----------------|
| `clean_employees.csv` | 3 valid employee rows, all 12 columns | 0 issues |
| `one_duplicate.csv` | 3 rows, rows 1 and 3 identical | 1 `duplicate_row` |
| `blank_rows.csv` | 2 valid rows, 2 fully blank lines, 1 row of only commas | 3 blank rows skipped, 0 issues |
| `missing_values.csv` | 2 rows: one missing `first_name`, one missing `performance_score` | 1 error `missing_value`, 1 warning `missing_value` |
| `invalid_emails.csv` | `deborah.hallATcompany.com`, `not-an-email`, `good@company.com` | 1 `email_at_sign`, 1 `invalid_email` |
| `inconsistent_dates.csv` | `22-Feb-2018`, `04/25/2020`, `2020-13-40`, `01/02/2020` | 2 `date_format`, 1 `invalid_date`, 1 `ambiguous_date` |
| `mixed_salary.csv` | `$53,176.67`, `53176.67`, `-100`, `abc` | 1 `salary_format`, 1 `negative_salary`, 1 `invalid_salary` |
| `all_problems.csv` | 5 rows covering duplicate, missing, invalid email, date format, salary format, age, performance, ambiguous department, whitespace | exact counts documented in `tests/fixtures/README.md`; no unexpected codes |
| `schema_mismatch.csv` | header `employee_id,first_name,email,notes`, 1 valid row | 9 `missing_column`, 1 `unexpected_column`, no crash |
| `empty.csv` | zero bytes | `DataLoadError`, GUI message, no traceback |

Also assert the real baseline:

- 1,050 data rows.
- 12 columns.
- 1,036 unique `employee_id` values.
- 14 duplicate ids.
- 14 duplicate full rows.
- 381 blank cells.
- 65 blank `first_name`, 63 blank `last_name`, 43 blank `email`,
  56 blank `phone`, 16 blank `hire_date`, 47 blank `salary`,
  40 blank `age`, 51 blank `performance_score`.

**Done when:**
```bash
nix-shell --run 'python3 -m pytest -v'
```
is green and every fixture count is asserted, not just eyeballed.

## Stage 10: Force Clean

Files: `force_clean.py`, `gui_app.py`, `tests/test_force_clean.py`,
`tests/fixtures/force_clean_cases.csv`.

1. `force_clean_dataset(dataset)` returns a cleaned dataset, a failed
   dataset, and a `ForceCleanReport`.
2. Infer names from emails and emails from names. Add numeric email
   suffixes on collision.
3. Deduplicate exact normalized rows before filling missing values. Keep the
   first copy.
4. Reassign duplicate ids with different data. Generate missing ids.
5. Fill missing phones with `(000) 000-0000`.
6. Fill missing dates, salaries, ages, and performance with medians.
7. Clamp age to 18 to 100 and performance to 1 to 10.
8. Canonicalize departments. Unknown or ambiguous values use the mode.
9. Fill missing city and state with their modes.
10. Send rows with no usable name and no email to the failed dataset.
11. Move any row that still has an error issue to the failed dataset.
12. The CLI writes the cleaned CSV, failed CSV, and report.
13. The GUI button runs the same function and keeps the failed dataset for
    Export Failed Rows.

**Done when:**
```bash
nix-shell --run 'python3 -m pytest tests/test_force_clean.py -v'
nix-shell --run 'python3 force_clean.py'
```
reports 1,031 rows out, 5 failed rows, 14 duplicates removed, and 0
remaining issues. The written cleaned CSV must reload with 0 issues.

## Stage 11: packaging and deliverable

1. Copy every fixture, `force_clean_cases.csv`, the force-cleaned CSV, the
   manual auto-fix comparison CSV, and `force_clean_report.txt` to
   `docjar/notebin/wk10/testfiles/`.
2. Copy screenshots to `docjar/notebin/wk10/imgbin/`.
3. Fill `docjar/notebin/wk10/park.jones.cleandeskwk10.md` section by
   section. Cite `[file.py:line]` for every behavior.
4. Export the Markdown or CherryTree node to
   `docjar/notebin/wk10/park.jones.cleandeskwk10.pdf`.
5. Update `README.md`, `results.md`, and `docjar/prompts.md`.
6. Run the full suite one last time and paste the real output into the
   appendix.

**Done when:** the PDF exists, the test files exist, the cleaned CSV exists,
and the last `results.md` run is green.

## notes for local and cloud models

- Paste file contents explicitly, one file per prompt.
- You run the commands. Paste the output back. Never invent it.
- Read every generated line before running it.
- Keep `docjar/prompts.md` current as you go.
- The sample data is dirty on purpose. Do not clean it outside the app.
- If a rule would change a value and the psd does not authorize it, stop and
  ask Jar.
