# CleanDesk: Week 10 Deliverable

<!-- version: 1.4 -->

## 1. Header block

| Field | Value |
|---|---|
| Course / week | CIT 244: Python II, week 10 |
| Student | Park Jones |
| Project | CleanDesk: employee data cleaning GUI |
| Versions covered | v0.1 scaffold through v0.4 Force Clean |
| Date | 2026-11-04 |
| AI used | opencode CLI, deepseek-v4.1-flash. Jar ran the desktop GUI checks and supplied the screenshots. |
| Environment | Python 3.13.17 via `shell.nix`, Tk 8.6, pytest 9.0.3, standard library only |
| Data | `data/employee_data_raw.csv`, 1,050 rows and 12 columns |

## 2. Table of contents

1. Header block
2. Table of contents
3. Overview
4. Code review
5. Thoughts and prompt timeline
6. Screenshots and testing
7. Test results summary
8. Limitations and reflection
9. Appendix

## 3. Overview

CleanDesk is a Tkinter desktop application that reads a CSV, flags data
problems, shows the flagged rows, lets the user correct them, searches and
filters by issue type, writes a cleaned copy, and exports rows that still
need manual work to `failed_records.csv`. It is built for the professor's
employee data but is not locked to its exact 12 columns. A missing column,
an unexpected column, blank rows, extra cells, or an empty file produce a
message or a schema note, not a traceback.

This round delivered the full rule set from the psd, the ten required test
fixtures, the first desktop bug fix, and Force Clean. The suite moved from
22 tests at the scaffold to 64 tests at v0.4. On the real raw file the app
reports 825 issues: 381 missing values, 95 department spelling variants, 91
phone formats, 67 date formats, 43 whitespace problems, 41 out-of-range
ages, 40 `AT` emails, 37 salary formats, 16 ambiguous dates, and 14
duplicate rows. Safe auto-fix applies 373 repairs and leaves 452 issues.

Force Clean is the new default answer to the boss's "fix it all" request.
It infers names from emails and emails from names, fills missing numbers
with medians, fills categories with modes, normalizes formats, removes the
14 exact duplicates, clamps age and performance, and sends the 5 rows with
no usable name and no email to `failed_records.csv`. The result is 1,031
cleaned rows with 0 remaining issues and 5 failed rows.

The build followed the week 9 process: a product specification, a staged
build plan, a standards file, a prompt log, and a test log with real output.
The first desktop session found a Tkinter lifecycle crash. That became
v0.3.1, which guards every dialog against a closed root and moves auto-fix
feedback to the status bar.

## 4. Code review

### 4.1 Entry point and GUI shell

`park.jones.cleandesk.py` is a thin entry point. It imports `gui_app.main`
and prints a clear `nix-shell` instruction if `_tkinter` is missing. The
filename carries Jar's name, as `dev-expectations.md` requires.

`gui_app.py` owns the window. The top bar has Open CSV, Auto-fix Safe
Issues, Force Clean All, Save Cleaned Copy, Export Failed Rows, Delete
Selected Row, search, and an issue filter. The main pane is a
`ttk.Treeview` table. The lower pane lists issue source line, column, code,
message, and severity.

The v0.3.1 fix is the important lifecycle change. `[gui_app.py:98]` binds
the window close handler and sets `is_closing` before Tk destroys the root.
`[gui_app.py:107]` checks `winfo_exists()` behind a `TclError` guard.
`[gui_app.py:117]` and the wrappers around it own every info, error, yes/no,
open, save, and string dialog. A dialog cannot run `grab` on a destroyed
application anymore. Auto-fix feedback moved to the status bar at
`[gui_app.py:632]`, so the zero-fix path no longer opens a modal.

The table is rebuilt per file at `[gui_app.py:280]`. Rows with an error issue
use a red tag, rows with only warnings use an amber tag, and the Treeview
item id is the 0-based data index. `[gui_app.py:494]` uses the row under the
pointer for issue navigation, not just the previous selection.
`[gui_app.py:523]` edits a cell with a guarded string dialog. `[gui_app.py:560]`
deletes a row after confirmation. `[gui_app.py:640]` saves a cleaned copy and
refuses the original path. `[gui_app.py:666]` exports failed rows.

### 4.2 CSV loading and schema report

`record_store.py` owns persistence only. `[record_store.py:97]` reads with
`utf-8-sig`, skips fully blank rows, pads short rows, records extra cells,
disambiguates duplicate headers, and reports missing and unexpected columns.
`[record_store.py:43]` is the `Dataset` record. `[record_store.py:249]`
builds the schema note shown above the table.

The data-safety rule is in `[record_store.py:175]`. `write_cleaned_copy`
resolves the output path and raises `ValueError` if it equals the source.
The original raw CSV is never opened for writing. `[record_store.py:205]`
writes only the selected failed rows. `[record_store.py:232]` and
`[record_store.py:240]` build the default cleaned and failed paths.

### 4.3 Issue model and detection

`[cleaning_rules.py:103]` is the `Issue` record: code, message, severity,
auto-fixable flag, row index, column, suggested value, source line. Schema
issues have no row index. Detection runs at `[cleaning_rules.py:768]`.

The rule set:

- Missing values: `error` for `employee_id`, `first_name`, `last_name`, and
  `email`; `warning` elsewhere.
- Duplicates: identical full row or repeated non-blank employee id. The
  first row stays the reference, and the user decides per row.
- Email: `AT` repair when the result is valid, otherwise `invalid_email`.
- Dates: ISO, `22-Feb-2018`, and `04/25/2020` are supported. A slash date
  with both parts at 12 or less is ambiguous and is not guessed.
- Phone: exactly 10 digits, normalized to `(123) 456-7890`.
- Salary: `Decimal` parsing, `$` and comma cleanup, negative salary error.
- Age: integer 18 to 100 only.
- Performance: integer 1 to 10 only.
- Department: known canonical map, unknown values warned, ambiguous short
  codes such as `M` left for the user.
- Text: leading and trailing whitespace, two-letter state, state case.

Detection is independent of Tkinter and of `record_store`. The GUI calls it
and renders the result.

### 4.4 Safe auto-fix

`[cleaning_rules.py:794]` applies only issues marked auto-fixable with a
suggested value. The safe set is email `AT`, non-ISO dates, phone formats,
salary formats, department variants, whitespace, and state case. Missing
values, duplicates, invalid emails, invalid dates, ambiguous dates, invalid
phones, invalid or negative salaries, out-of-range ages and performance, and
ambiguous departments are never changed automatically.

The raw file takes 373 fixes. A second pass returns 0, which is now pinned by
tests. That was the condition behind the desktop crash.

### 4.5 Correction, save, and failed export

The user edits a cell by double-clicking it. Blanking a non-empty cell asks
for confirmation. Deleting a row asks for confirmation and removes it from
the working set. The cleaned copy keeps the loaded column order. The failed
file keeps the same header and contains only rows with at least one
remaining `error` issue.

The force-clean deliverable run wrote:

- `docjar/notebin/wk10/testfiles/employee_data_cleaned.csv`: 1,031 rows,
  0 remaining issues.
- `docjar/notebin/wk10/testfiles/failed_records.csv`: 5 rows with no usable
  name and no usable email.
- `docjar/notebin/wk10/testfiles/employee_data_manual_autofix.csv`: the
  earlier 1,050-row auto-fix copy, kept beside the new cleaned file.

### 4.6 Search and filter

Free-text search matches any cell, case-insensitive. The filter list covers
all rows, all flagged rows, duplicates, missing values, invalid emails, date
issues, salary issues, out of range, and schema. Search and filter combine.
The v0.3.1 audit added `[gui_app.py:353]`, a per-row issue cache, so the
filter and render paths no longer scan every issue for every row.

### 4.7 Force Clean

`force_clean.py` is the automatic path. `[force_clean.py:564]`
`force_clean_dataset()` returns a cleaned dataset, a failed dataset, and a
`ForceCleanReport` at `[force_clean.py:51]`. The report counts every
inference, fill, clamp, normalization, duplicate removal, and failed row.
The CLI entry is `[force_clean.py:715]`, and the GUI button is
`[gui_app.py:592]`.

The inference order is deliberate. Names and emails are inferred first, so
the identity check uses the best available values. Exact duplicates are
removed before missing values are filled, which keeps two rows that differ
only by a blank from being collapsed. Duplicate ids with different data are
kept and the later row gets a new numeric id. The remaining blanks are
filled from medians and modes computed from the source file. Any row that
still has an error issue after the fills is moved to the failed dataset.

The GUI button calls the same function as the CLI. The CLI writes the
cleaned CSV, the failed CSV, and the report. The report is the evidence that
the app does not hide what it invented.

### 4.8 Tests and fixtures

The suite is 64 tests in four files:

- `tests/test_record_store.py`: raw load, empty file, header-only file,
  blank rows, schema mismatch, short and long rows, duplicate headers, and
  write safety.
- `tests/test_cleaning_rules.py`: every rule, auto-fix, idempotence, money
  parsing, and date parsing.
- `tests/test_fixtures.py`: exact counts for the ten fixture files and the
  real raw baseline, including the 373-fix result.
- `tests/test_force_clean.py`: inference, duplicate removal, id reassign,
  phone fill, medians, clamps, ambiguous dates, failed rows, raw counts,
  idempotence, and source immutability.

### 4.9 The desktop bug fix

The first desktop session reported:

```text
_tkinter.TclError: can't invoke "grab" command: application has been destroyed
```

The app tried to open an auto-fix messagebox after the root had already been
torn down. The fix is lifecycle safety, not a rule change: close handler,
root-alive guard, centralized dialog wrappers, and status-bar feedback. The
same audit fixed the issue-panel double click and removed the O(rows x
issues) scans.

## 5. Thoughts and prompt timeline

### 5.1 Setup

Jar's prompt:

> read this repo: ... wk9 ... the goal is to mirror the planning and setup
> to get this to run. core parts; buildplan file, agent / standards files,
> + other files with comments inside ...

The model read the week 9 authority docs, psd, build plan, prompt log, and
week 10 `my thoughts.md`. It proposed the CleanDesk scaffold and found that
the host Python has no `_tkinter`, so `shell.nix` became the environment.

### 5.2 Decisions

Jar's prompt:

> you can adjust the contents of the psd and build plan, but it is needed to
> be specific, ask me questions for things not covered.

Jar chose the week 10 root, the CleanDesk name, cleaned-copy-only saving,
per-row duplicate decisions, a known department map with ambiguous codes
left flagged, hard bounds only, issue filter plus free text plus duplicate
view, and AI-generated fixtures with known counts.

### 5.3 Detection

Jar's prompt:

> alright ran a test, it functions. lets keep at the next stage. go!

The model implemented the full psd rule set and safe auto-fix. The suite
moved from 22 to 45 tests. The raw diagnostic produced 825 issues, 373 safe
fixes, and 452 remaining.

### 5.4 Fixtures

Jar's prompt:

> alright i tested, looks good sofar. you may proceed.

The model created the ten fixture CSVs and `tests/test_fixtures.py`. The
suite moved to 57 tests.

### 5.5 GUI stability

Jar's prompt:

> got this error ... `can't invoke "grab" command: application has been
> destroyed` ... happened when i searched and then auto fixed. and then also
> tried to save the file.

The model fixed the dialog lifecycle, added idempotence tests, and moved to
58 tests. Jar's note after the session is recorded in `results.md`:
"seems to be fixed and closing is handled".

### 5.6 Force Clean

Jar's new note:

> i seem to notice he wants the app to fix it all for the user and not act
> like a tool to manually clean the data ... add a core function called
> force clean.

The model built `force_clean.py`, the GUI button, the CLI, the fixture, and
six new tests. Jar chose to keep the old manual auto-fix CSV beside the new
force-cleaned CSV and to use the CLI report because the Force Clean
screenshot was lost. The raw file result is 1,031 cleaned rows, 5 failed
rows, and 0 remaining issues.

## 6. Screenshots and testing

### 6.1 Empty state

![CleanDesk first launch](imgbin/01-empty.png)

The app opens with the top bar, empty table, issue panel, and a clear "Open
a CSV to begin" message.

### 6.2 Raw file loaded

![Raw employee CSV loaded](imgbin/02-loaded-raw.png)

The professor's CSV loads as 1,050 rows and 12 columns. The issue panel
reports 825 issues, 242 errors, and 445 warnings. Red rows carry errors and
amber rows carry warnings.

### 6.3 Search

![Search for tim](imgbin/03-search.png)

Searching `tim` filters the table to matching rows while keeping the issue
tags and status counts.

### 6.4 Missing values fixture

![Missing values fixture](imgbin/04-missing-values.png)

The missing-values fixture shows a blank `first_name` as a red error and a
blank `performance_score` as an amber warning.

### 6.5 Out-of-range fixture

![Out-of-range performance](imgbin/05-out-of-range.png)

A deliberately bad performance score produces one `performance_out_of_range`
error and selects the row in the issue panel.

### 6.6 Test progression

![22 tests passed](imgbin/06-tests-22.png)

The v0.1 scaffold run passed 22 tests.

![45 tests passed](imgbin/07-tests-45.png)

The v0.2 detection run passed 45 tests. The final v0.4 run passes 64; the
terminal output is in the appendix.

### 6.7 Force Clean report

The desktop Force Clean screenshot was lost. The real CLI report is the
evidence instead:

```text
Force Clean Report
rows_in: 1050
rows_out: 1031
failed_rows: 5
duplicates_removed: 14
names_inferred: 123
emails_inferred: 38
emails_normalized: 68
phones_normalized: 91
phones_filled: 55
dates_normalized: 83
ambiguous_dates_resolved: 16
dates_filled: 16
salaries_normalized: 37
salaries_filled: 46
ages_filled: 38
ages_clamped: 41
performance_filled: 51
departments_normalized: 95
whitespace_trimmed: 43
remaining_issues: 0
```

## 7. Test results summary

Version: v0.4 | Latest run: 2026-11-04 | Runner:
`nix-shell --run 'python3 -m pytest -v'` | 64/64 passed

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Nix shell | Python 3.13.17, pytest 9.0.3, Tk 8.6 | Pass |
| Data | Raw load | 1,050 rows, 12 columns | Pass |
| Data | Empty file | `DataLoadError` | Pass |
| Data | Schema | missing and unexpected columns | Pass |
| Data | Blank rows | skipped and counted | Pass |
| Safety | Save | cleaned copy refuses original | Pass |
| Rule | Missing values | error and warning split | Pass |
| Rule | Duplicates | duplicate row and duplicate id | Pass |
| Rule | Email | AT repair and invalid pattern | Pass |
| Rule | Date | format, ambiguous, invalid | Pass |
| Rule | Phone | canonical format and digit count | Pass |
| Rule | Salary | format, negative, invalid | Pass |
| Rule | Age and performance | bounds and integers | Pass |
| Rule | Department | canonical map and ambiguous code | Pass |
| Rule | Text | whitespace and state | Pass |
| Rule | Auto-fix | seven fixes leave a clean row | Pass |
| Rule | Idempotence | second fix pass returns 0 | Pass |
| Fixture | Ten cases | exact counts per file | Pass |
| Force | Inference | names from email, email from names | Pass |
| Force | Duplicates | 14 exact duplicates removed | Pass |
| Force | Fills | medians, modes, phone placeholder | Pass |
| Force | Clamps | age and performance bounds | Pass |
| Force | Failed rows | 5 identity-less rows exported | Pass |
| Force | Idempotence | second Force Clean makes 0 changes | Pass |
| Baseline | Raw counts | 825 before, 452 after 373 fixes | Pass |
| Baseline | Force Clean | 1,031 cleaned, 5 failed, 0 issues | Pass |
| Suite | Full run | 64 passed | Pass |

## 8. Limitations and reflection

- CleanDesk never overwrites the original file. It writes a cleaned copy.
  This is a deliberate deviation from the assignment wording, chosen for
  data safety.
- Standard Tkinter has no native drag-and-drop, so the app uses a file
  dialog.
- The app is CSV-only. Excel files must be exported to CSV first.
- Generic CSVs are displayed, searched, and exported, but employee-specific
  rules run only on matching columns.
- Manual mode does not impute missing values and flags ambiguous dates and
  department codes. Force Clean does impute, resolves slash dates as
  MM/DD/YYYY, and fills unknown departments with the mode.
- Force Clean invents values: medians, modes, inferred names and emails,
  and phone placeholders. The report exposes every count so the assumption
  is visible.
- Only hard bounds are used. Statistical outlier detection is out of scope.
- The app loads the whole CSV into memory. Streaming is out of scope.
- The GUI was tested manually by Jar. The headless build session could run
  the tests and compile checks, but not the window itself.
- The Force Clean desktop screenshot was lost, so the deliverable uses the
  real CLI report instead.
- Model log: opencode CLI with deepseek-v4.1-flash for the scaffold, rules,
  tests, and docs. Jar ran the desktop GUI and supplied screenshots. Jar's
  note after the GUI fix: "seems to be fixed and closing is handled"
  (`results.md`).

## 9. Appendix

### 9.1 pytest output

```text
$ nix-shell --run 'python3 -m pytest -q'
................................................................         [100%]
64 passed in 0.48s

$ nix-shell --run 'python3 force_clean.py'
rows_in: 1050
rows_out: 1031
failed_rows: 5
duplicates_removed: 14
remaining_issues: 0
```

### 9.2 Problems and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| Raw file rejected a very large performance score | No upper bound in the early scaffold | Hard bounds 1 to 10 and 18 to 100, with error issues |
| `TclError: can't invoke "grab" command: application has been destroyed` | Modal opened after the root was destroyed | Close flag, `_root_alive()`, dialog wrappers, status-bar auto-fix |
| Auto-fix could be run twice | No proof that the second pass was a no-op | Idempotence tests for a small row and the real file |
| Issue panel double click could use the old selection | Callback read `selection()` only | Use `identify_row(event.y)` first |
| Generated CSV looked like it had trailing whitespace | `csv` wrote CRLF line endings | Set `lineterminator="\n"` in both CSV writers |
| First Force Clean draft reported 0 duplicates | Email uniqueness ran before dedupe, so duplicate rows looked different | Deduplicate first, then enforce unique emails |
| First Force Clean draft reassigned every employee id | The used-id set was pre-filled with every id | Track used ids sequentially and reserve future ids separately |

### 9.3 Files touched

| File | Version | Responsibility |
|------|---------|----------------|
| `cleaning_rules.py` | 0.2 | issue model and full rule set |
| `record_store.py` | 0.1.1 | CSV load, schema, cleaned and failed writes |
| `force_clean.py` | 0.1 | inference, fills, clamps, duplicates, CLI report |
| `gui_app.py` | 0.3 | Tkinter view, Force Clean button, dialogs |
| `park.jones.cleandesk.py` | 0.1 | entry point |
| `tests/test_cleaning_rules.py` | 0.3 | rule and auto-fix tests |
| `tests/test_record_store.py` | 0.1 | CSV edge cases and write safety |
| `tests/test_fixtures.py` | 0.2 | exact fixture and baseline counts |
| `tests/test_force_clean.py` | 0.1 | force-clean inference, fills, raw counts |
| `tests/fixtures/*.csv` | fixture | ten test inputs plus force-clean cases |
| `docjar/park.jones.psd.md` | 1.1 | product specification |
| `buildplan.md` | 1.4 | staged build and progress |
| `results.md` | 1.5 | test log, fixes, Force Clean, packaging |
| `README.md` | 0.4 | run commands and module map |
| `docjar/prompts.md` | 1.5 | chronological prompt log |

### 9.4 Reproduction commands

```bash
nix-shell
python3 park.jones.cleandesk.py
nix-shell --run 'python3 -m pytest -v'
nix-shell --run 'python3 force_clean.py'
```

### 9.5 Deliverable files

- `docjar/notebin/wk10/park.jones.cleandeskwk10.pdf`
- `docjar/notebin/wk10/testfiles/employee_data_cleaned.csv`
- `docjar/notebin/wk10/testfiles/failed_records.csv`
- `docjar/notebin/wk10/testfiles/force_clean_report.txt`
- `docjar/notebin/wk10/testfiles/employee_data_manual_autofix.csv`
- `docjar/notebin/wk10/testfiles/*.csv`
