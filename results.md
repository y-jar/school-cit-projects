# CleanDesk Test Results Log

<!-- version: 1.0 -->

Version: v0.1 | Latest run: 2026-11-03 | Runner: `nix-shell --run 'python3 -m pytest -v'` | 22/22 passed

## v0.1 run - 2026-11-03 (latest, 22/22 passed)

This is the scaffold version. It adds the authority docs, the psd, the
build plan, the Tkinter shell, the CSV loader with schema reporting, the
basic issue model, cell editing, row deletion, search, issue filtering,
cleaned-copy save, failed-row export, and 22 pytest checks. The full rule
set in `docjar/park.jones.psd.md` section 3.3 is the build target.

The test run used the real raw CSV and temporary CSV files. The GUI module
imports cleanly under `shell.nix` (Tk 8.6). A full window launch was not
run in this headless session, so the screenshot evidence is still open.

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
blank_rows_skipped 0
missing_columns []
unexpected_columns []
issues 395
{'duplicate_row': 14, 'missing_value': 381}
uncleanable_rows 170
```

## Thoughts (Jar) - v0.1

[AI INPUT] Candidate draft, replace with Jar's own words: the scaffold now
mirrors the week 9 process, keeps the original file read-only, and gives a
local model one stage at a time. The open question is how far the app should
auto-fix before the user decides, especially for dates and departments.

<!--
MODEL INSTRUCTION
Replace the candidate draft with Jar's edited thoughts. Never present the
draft as final.
-->
