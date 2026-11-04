# README - CleanDesk

CIT 244 Python II, week 10. A Tkinter desktop app that loads a CSV, flags
data problems, supports correction, search, cleaned-copy save, and failed
record export.

<!-- version: 0.1 -->

## Status

v0.1 scaffold. The window opens, loads a CSV, displays the table, reports
schema notes, detects missing values and duplicate rows, supports cell
editing, row deletion, search, issue filtering, cleaned-copy save, and
failed-row export. The current pytest baseline is 22 passed. The full rule
set in `docjar/park.jones.psd.md` is the build target.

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
| `tests/fixtures/` | small CSVs with documented issue counts |
| `shell.nix` | Python with tkinter and pytest |
| `data/employee_data_raw.csv` | working copy of the professor's input |
| `docjar/` | psd, prompt log, deliverable, screenshots, test files |

## Per-version features

- v0.1: scaffold. Authority docs, psd, build plan, Tkinter shell, CSV
  loader with schema report, basic missing and duplicate detection,
  search and issue filter, cell editing, row deletion, cleaned-copy save,
  failed-row export, and pytest scaffold.
