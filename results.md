# CleanDesk Test Results Log

<!-- version: 1.5 -->

Version: v0.4 | Latest run: 2026-11-04 | Runner: `nix-shell --run 'python3 -m pytest -v'` | 64/64 passed

## v0.4 run - 2026-11-04 (latest, 64/64 passed)

This version adds Force Clean, the automatic path that fixes the whole
employee file instead of only flagging problems. `force_clean.py` infers
names and emails, fills medians and modes, normalizes formats, removes exact
duplicates, reassigns duplicate ids, clamps age and performance, and sends
rows with no usable identity to the failed dataset. The GUI has a Force
Clean All button, and the CLI produces the deliverable CSVs and report.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Engine | Name inference | email `park.jones@...` supplies `Park` | Pass |
| Engine | Email inference | names supply `grace.hopper@company.com` | Pass |
| Engine | Duplicates | exact duplicate removed, first kept | Pass |
| Engine | Duplicate ids | different row gets a new id | Pass |
| Engine | Phone fill | missing phone becomes `(000) 000-0000` | Pass |
| Engine | Median fills | salary, age, and performance | Pass |
| Engine | Clamps | age 10 becomes 18, performance 11 becomes 10 | Pass |
| Engine | Dates | ambiguous slash date becomes MM/DD/YYYY | Pass |
| Engine | Failed rows | no-name, no-email row goes to failed | Pass |
| Engine | Idempotence | second pass makes 0 changes | Pass |
| Baseline | Raw result | 1,031 cleaned, 5 failed, 0 issues | Pass |
| Suite | Full run | 64 tests pass | Pass |

### Force Clean report

```text
rows_in: 1050
rows_out: 1031
failed_rows: 5
duplicates_removed: 14
names_inferred: 123
emails_inferred: 38
emails_normalized: 68
phones_normalized: 91
phones_replaced: 0
phones_filled: 55
dates_normalized: 83
ambiguous_dates_resolved: 16
dates_filled: 16
salaries_normalized: 37
salaries_filled: 46
ages_filled: 38
ages_clamped: 41
performance_filled: 51
performance_clamped: 0
departments_normalized: 95
departments_filled: 0
cities_normalized: 0
cities_filled: 0
states_normalized: 0
states_filled: 0
whitespace_trimmed: 43
employee_ids_generated: 0
employee_ids_reassigned: 0
remaining_issues: 0
```

### Failed tests and fixes

No failures in this run.

### Live-run snippet

```text
$ nix-shell --run 'python3 -m pytest -q && python3 -m py_compile ...'
64 passed in 0.48s
compile-ok

$ nix-shell --run 'python3 force_clean.py > .../force_clean_report.txt'
rows_out: 1031
failed_rows: 5
duplicates_removed: 14
remaining_issues: 0
```

### Deliverable packaging - 2026-11-04

- `employee_data_cleaned.csv`: 1,031 force-cleaned rows, 0 issues.
- `failed_records.csv`: 5 identity-less rows.
- `employee_data_manual_autofix.csv`: the earlier 1,050-row auto-fix copy,
  kept beside the new cleaned file.
- `force_clean_report.txt`: the CLI report above.
- PDF regenerated from the updated Markdown.

## Thoughts (Jar) - v0.4

[AI INPUT] Candidate draft, replace with Jar's own words: the boss wanted
the app to fix it all, not just point at problems. Force Clean keeps the
review workflow, but the default path now produces a clean file and sends
only the five identity-less rows to failed records.

<!--
MODEL INSTRUCTION
Replace the candidate draft with Jar's edited thoughts. Never present the
draft as final.
-->

---

## v0.3.1 run - 2026-11-03 (archived, 58/58 passed)

This is the GUI stability fix from the first desktop session. The app could
raise `TclError: can't invoke "grab" command: application has been destroyed`
when a modal dialog opened after the root window had been torn down.
`gui_app.py` now tracks a closing flag, binds the window close handler,
guards every dialog behind a root-alive check, and reports auto-fix results
in the status bar instead of a modal. The same pass removed the O(rows x
issues) scan in the table and filter paths and fixed issue-panel double
clicks to use the row under the pointer.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Fix | Close safety | close flag plus `winfo_exists()` guard | Pass (structural, no display) |
| Fix | Dialog wrappers | info, error, yes/no, open, save, string | Pass (structural, no display) |
| Fix | Auto-fix zero path | second pass returns 0 | Pass |
| Fix | Issue panel click | event row used before selection | Pass (structural, no display) |
| Perf | Row issue cache | filter and render use `issues_by_row` | Pass |
| Perf | Schema compare | expected header set built once | Pass |
| Suite | Full run | 58 tests pass | Pass |

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| Manual GUI, auto-fix after search | `TclError: can't invoke "grab" command: application has been destroyed` | The root was gone before the modal ran. Added a close flag, `_root_alive()`, and centralized dialog wrappers. Auto-fix feedback now uses the status bar. |
| Manual GUI, save after the traceback | Same root-state risk in save and export dialogs | Save, export, open, edit, and confirm dialogs all use the guarded wrappers. |
| Generated cleaned CSV | `git diff --check` treated CRLF as trailing whitespace | Set `lineterminator="\n"` in both CSV writers. |

### Live-run snippet

```text
$ nix-shell --run 'python3 -m pytest -q && python3 -m py_compile ...'
58 passed in 0.22s
compile-ok

$ nix-shell --run 'python3 -m pytest -q && python3 -m py_compile ...'   # final
58 passed in 0.20s
compile-ok
```

### Deliverable packaging - 2026-11-04

The app engine wrote the deliverable data files from the raw CSV:

- `docjar/notebin/wk10/testfiles/employee_data_cleaned.csv`: 1,050 rows,
  373 safe fixes applied.
- `docjar/notebin/wk10/testfiles/failed_records.csv`: 223 rows with
  remaining errors.

The write-up is `docjar/notebin/wk10/park.jones.cleandeskwk10.md`. The PDF
was generated with pandoc and xelatex as
`docjar/notebin/wk10/park.jones.cleandeskwk10.pdf` (465 KB). Screenshots
were copied to clean names under `docjar/notebin/wk10/imgbin/`.

## Thoughts (Jar) - v0.3.1

seems to be fixed and closing is handled

<!--
MODEL INSTRUCTION
Replace the candidate draft with Jar's edited thoughts. Never present the
draft as final.
-->

---

## v0.3 run - 2026-11-03 (archived, 57/57 passed)

This version completes buildplan stage 9. It adds the ten fixture CSVs and
`tests/test_fixtures.py`, which pins exact counts for each fixture and for
the real raw-file baseline. No application code changed in this version.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Fixture | Clean file | 3 rows, 0 issues | Pass |
| Fixture | One duplicate | 1 `duplicate_row` | Pass |
| Fixture | Blank rows | 3 blank rows skipped, 0 issues | Pass |
| Fixture | Missing values | 2 issues, 1 error and 1 warning | Pass |
| Fixture | Invalid emails | 1 `email_at_sign`, 1 `invalid_email` | Pass |
| Fixture | Inconsistent dates | 2 `date_format`, 1 `ambiguous_date`, 1 `invalid_date` | Pass |
| Fixture | Mixed salary | 1 `salary_format`, 1 `negative_salary`, 1 `invalid_salary` | Pass |
| Fixture | All problems | exact 9-code count | Pass |
| Fixture | Schema mismatch | 9 `missing_column`, 1 `unexpected_column` | Pass |
| Fixture | Empty file | `DataLoadError` | Pass |
| Baseline | Raw counts | 825 issues, exact per-code counts | Pass |
| Baseline | Auto-fix | 373 fixes, 452 remaining, exact codes | Pass |
| Suite | Full run | 57 tests pass | Pass |

### Failed tests and fixes

No failures in this run.

### Live-run snippet

```text
$ nix-shell --run 'python3 -m pytest -v'
platform linux -- Python 3.13.17, pytest-9.0.3
collected 57 items
...
============================== 57 passed in 0.20s ===============================
```

## Thoughts (Jar) - v0.3

closing isnt handled well. plus bug

<!--
MODEL INSTRUCTION
Replace the candidate draft with Jar's edited thoughts. Never present the
draft as final.
-->

---

## v0.2 run - 2026-11-03 (archived, 45/45 passed)

This version completes the detection engine from buildplan.md stage 2 and
the safe auto-fix path from stage 3. `cleaning_rules.py` now detects schema
notes, missing values, duplicate rows and ids, email problems, date
problems, phone formats, salary formats, age and performance bounds,
department variants, whitespace, and state formats. Auto-fix applies only
the safe suggestions allowed by the psd.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Nix shell | Python 3.13.17, pytest 9.0.3, Tk 8.6 import | Pass |
| Data | Raw load | 1,050 rows, 12 columns, no schema notes | Pass |
| Data | Empty, header-only | `DataLoadError` for both | Pass |
| Data | Blank rows | two blank rows skipped | Pass |
| Data | Schema | missing and unexpected columns reported | Pass |
| Data | Short and long rows | padding and extra-cell reporting | Pass |
| Data | Duplicate headers | `email_2` suffix and duplicate list | Pass |
| Safety | Original write | cleaned copy refuses original path | Pass |
| Safety | Cleaned copy | new file written, original bytes unchanged | Pass |
| Safety | Failed export | only selected rows written | Pass |
| Rule | Missing values | error for critical column, warning otherwise | Pass |
| Rule | Duplicates | duplicate row and duplicate id | Pass |
| Rule | Email | AT repair and invalid pattern | Pass |
| Rule | Date | format, ambiguous slash date, invalid date | Pass |
| Rule | Phone | format normalized, wrong digit count rejected | Pass |
| Rule | Salary | format, negative, invalid | Pass |
| Rule | Age | integer and 18 to 100 bounds | Pass |
| Rule | Performance | integer and 1 to 10 bounds | Pass |
| Rule | Department | canonical map, ambiguous code, unknown value | Pass |
| Rule | Text | whitespace, state case, invalid state | Pass |
| Rule | Auto-fix | seven safe fixes leave a clean row | Pass |
| Rule | Generic CSV | absent employee columns are skipped | Pass |
| Baseline | Raw diagnostic | 825 issues before fixes, 452 after | Pass |

### Raw-file diagnostic

The raw CSV produced 825 issues before auto-fix:

| Code | Count |
|------|-------|
| `missing_value` | 381 |
| `department_format` | 95 |
| `phone_format` | 91 |
| `date_format` | 67 |
| `whitespace` | 43 |
| `age_out_of_range` | 41 |
| `email_at_sign` | 40 |
| `salary_format` | 37 |
| `ambiguous_date` | 16 |
| `duplicate_row` | 14 |

Auto-fix applied 373 safe fixes. The remaining 452 issues are:

| Code | Count |
|------|-------|
| `missing_value` | 381 |
| `age_out_of_range` | 41 |
| `ambiguous_date` | 16 |
| `duplicate_row` | 14 |

Those remaining codes are correctly not auto-fixed: blanks are not imputed,
out-of-range ages need a human decision, ambiguous dates cannot be guessed,
and duplicates need a per-row choice.

### Failed tests and fixes

No failures in this run.

### Live-run snippet

```text
$ nix-shell --run 'python3 -m pytest -v'
platform linux -- Python 3.13.17, pytest-9.0.3
collected 45 items
...
============================== 45 passed in 0.04s ===============================

$ nix-shell --run 'python3 - <<"PY" ... PY'
rows 1050 columns 12
issues 825
...
auto_fixes 373
issues_after_fix 452

$ nix-shell --run 'python3 -m pytest -q && python3 -m py_compile ...'
44 passed in 0.06s
compile-ok

$ nix-shell --run 'python3 -m py_compile gui_app.py && python3 -m pytest -q'
44 passed in 0.03s

$ nix-shell --run 'python3 -m pytest -q'   # after the generic CSV test
45 passed in 0.04s

$ nix-shell --run 'python3 -m pytest -q'   # final check
45 passed in 0.03s
```

## Thoughts (Jar) - v0.2

[AI INPUT] Candidate draft, replace with Jar's own words: the detection
engine now covers the whole psd rule set, and the auto-fix count shows how
much of the raw file is safe to fix mechanically. The remaining work is the
human decisions: blanks, impossible ages, ambiguous dates, and duplicates.

<!--
MODEL INSTRUCTION
Replace the candidate draft with Jar's edited thoughts. Never present the
draft as final.
-->

---

## v0.1 run - 2026-11-03 (archived, 22/22 passed)

This was the runnable scaffold: authority docs, psd, build plan, Tkinter
shell, CSV loader with schema reporting, basic issue model, cell editing,
row deletion, search, issue filtering, cleaned-copy save, failed-row export,
and 22 pytest checks.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Nix shell | Python 3.13.17, pytest 9.0.3, Tk 8.6 import | Pass |
| Data | Raw load | 1,050 rows, 12 columns, no schema notes | Pass |
| Data | Empty file | `DataLoadError` | Pass |
| Data | Header only | `DataLoadError` | Pass |
| Data | Blank rows | two blank rows skipped | Pass |
| Data | Schema | missing and unexpected columns reported | Pass |
| Data | Short row | padded with empty values | Pass |
| Data | Extra cells | reported, known columns not shifted | Pass |
| Data | Duplicate headers | `email_2` suffix and duplicate list | Pass |
| Safety | Original write | cleaned copy refuses original path | Pass |
| Safety | Cleaned copy | new file written, original bytes unchanged | Pass |
| Safety | Failed export | only selected rows written | Pass |
| Rule | Missing values | error for critical column, warning otherwise | Pass |
| Rule | Duplicate row | one `duplicate_row` on row 2 | Pass |
| Rule | Duplicate id | one `duplicate_id` when rows differ | Pass |
| Rule | Schema issue rows | schema notes have no row index | Pass |
| Rule | Clean row | no issues | Pass |
| Rule | Auto-fix helper | only suggested, auto-fixable values applied | Pass |
| Rule | Uncleanable rows | error severity selects rows | Pass |
| Rule | Summary | stable sorted counts | Pass |
| Rule | Money parse | `$53,176.67` becomes `Decimal("53176.67")` | Pass |
| Rule | Date parse | `22-Feb-2018` parses, invalid date returns None | Pass |
| Baseline | Raw diagnostic | 381 `missing_value` and 14 `duplicate_row`, 170 uncleanable rows | Pass |

### Failed tests and fixes

No failures in this run.

### Live-run snippet

```text
$ nix-shell --run 'python3 -m pytest -v'
platform linux -- Python 3.13.17, pytest-9.0.3
collected 22 items
...
============================== 22 passed in 0.04s ===============================

$ nix-shell --run 'python3 -c "import tkinter, gui_app, cleaning_rules, record_store; print(...)"'
tk 8.6 modules ok

$ nix-shell --run 'python3 - <<"PY" ... PY'
rows 1050 columns 12
issues 395
{'duplicate_row': 14, 'missing_value': 381}
uncleanable_rows 170
```

## Thoughts (Jar) - v0.1

[AI INPUT] Candidate draft, replace with Jar's own words: the scaffold now
mirrors the week 9 process, keeps the original file read-only, and gives a
local model one stage at a time. The open question is how far the app should
auto-fix before the user decides, especially for dates and departments.
