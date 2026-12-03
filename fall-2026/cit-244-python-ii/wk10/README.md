# README - CleanDesk

CIT 244 Python II, week 10. A Tkinter desktop app that loads a CSV, flags
data problems, supports correction, search, cleaned-copy save, and failed
record export.

<!-- version: 0.4 -->

## Status

v0.4 Force Clean. The window opens, loads a CSV, displays the table, reports
schema notes, detects the full psd rule set, and supports both safe auto-fix
and Force Clean All. Force Clean infers names and emails, fills medians and
modes, normalizes formats, removes exact duplicates, clamps bounds, and sends
unresolvable identity rows to failed records. The raw file becomes 1,031
cleaned rows with 0 remaining issues and 5 failed rows. The current pytest
baseline is 64 passed.

## Run

The host Python has no `_tkinter`. Use the Nix shell:

```bash
nix-shell
python3 park.jones.cleandesk.py
```

The app defaults to `data/employee_data_raw.csv` when you open a file. It
never overwrites the original. Save Cleaned Copy writes a new file, and
Export Failed Rows writes `failed_records.csv`.

Force Clean also runs from the command line:

```bash
nix-shell --run 'python3 force_clean.py'
nix-shell --run 'python3 force_clean.py data/employee_data_raw.csv cleaned.csv failed.csv'
```

The default output paths are the deliverable files. The CLI prints the
`Force Clean Report` shown in `docjar/notebin/wk10/testfiles/force_clean_report.txt`.

## Test

```bash
nix-shell --run 'python3 -m pytest -v'
```

## Module map

| Module | Responsibility |
|--------|----------------|
| `park.jones.cleandesk.py` | thin entry point, name in filename |
| `gui_app.py` | Tkinter window, table, issue panel, search, edit, save, export |
| `force_clean.py` | force-clean engine, report, and CLI |
| `cleaning_rules.py` | issue model, detection rules, auto-fix, summaries |
| `record_store.py` | CSV load, schema report, cleaned and failed writes |
| `tests/conftest.py` | puts the project root on pytest's import path |
| `tests/test_record_store.py` | CSV edge cases and write safety |
| `tests/test_cleaning_rules.py` | issue model and detection rules |
| `tests/test_fixtures.py` | exact issue counts for the ten fixture files |
| `tests/test_force_clean.py` | force-clean counts, inference, idempotence |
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
- v0.4: Force Clean. Inference from names and emails, median/mode fills,
  format normalization, duplicate removal, failed-row export, CLI report,
  and 6 new tests (64 total). Raw result: 1,031 cleaned rows, 5 failed rows,
  0 remaining issues.
