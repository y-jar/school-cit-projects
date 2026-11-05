# README - CleanDesk

CIT 244 Python II, week 10. A Tkinter desktop app that loads a CSV, flags
data problems, supports correction, search, cleaned-copy save, and failed
record export.

<!-- version: 0.3.1 -->

## Status

v0.3.1 GUI stability fix. The window opens, loads a CSV, displays the table,
reports schema notes, and detects the full psd rule set: missing values,
duplicates, email problems, date problems, phone formats, salary formats,
age and performance bounds, department variants, whitespace, and state
formats. Safe auto-fix is wired and tested. Dialog calls now guard against a
closed root, and auto-fix feedback uses the status bar. The ten required
fixture CSVs pin exact counts. The current pytest baseline is 58 passed.

## Run

The host Python has no `_tkinter`. Use the Nix shell:

```bash
nix-shell
python3 park.jones.cleandesk.py
```

The app defaults to `data/employee_data_raw.csv` when you open a file. It
never overwrites the original. Save Cleaned Copy writes a new file, and
Export Failed Rows writes `failed_records.csv`.

## Test

```bash
nix-shell --run 'python3 -m pytest -v'
```

## Module map

| Module | Responsibility |
|--------|----------------|
| `park.jones.cleandesk.py` | thin entry point, name in filename |
| `gui_app.py` | Tkinter window, table, issue panel, search, edit, save, export |
| `cleaning_rules.py` | issue model, detection rules, auto-fix, summaries |
| `record_store.py` | CSV load, schema report, cleaned and failed writes |
| `tests/conftest.py` | puts the project root on pytest's import path |
| `tests/test_record_store.py` | CSV edge cases and write safety |
| `tests/test_cleaning_rules.py` | issue model and detection rules |
| `tests/test_fixtures.py` | exact issue counts for the ten fixture files |
| `tests/fixtures/` | small CSVs with documented issue counts |
| `shell.nix` | Python with tkinter and pytest |
| `data/employee_data_raw.csv` | working copy of the professor's input |
| `docjar/` | psd, prompt log, deliverable, screenshots, test files |

## Per-version features

- v0.1: scaffold. Authority docs, psd, build plan, Tkinter shell, CSV
  loader with schema report, basic missing and duplicate detection,
  search and issue filter, cell editing, row deletion, cleaned-copy save,
  failed-row export, and pytest scaffold.
- v0.2: detection engine. Full psd section 3.3 rule set, safe auto-fix
  suggestions, 23 new rule tests (45 total), and a raw-file diagnostic:
  825 issues before fixes and 452 after 373 safe fixes.
- v0.3: fixture suite. Ten fixture CSVs under `tests/fixtures/`, 12 new
  exact-count tests (57 total), including the empty file, schema mismatch,
  all-problems file, raw baseline counts, and the auto-fix result.
- v0.3.1: GUI stability fix. Close handler, root-alive guards, centralized
  dialog wrappers, status-bar auto-fix feedback, cached per-row issues, and
  an idempotence test (58 total).
