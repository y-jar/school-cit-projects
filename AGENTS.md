# AGENTS.md - CleanDesk (CIT 244 wk10)

<!-- version: 1.4 -->

<!--
MODEL INSTRUCTION
This file tells you what the repo is and which file owns which job.
BUILD ROLE: read the file-role table before touching a module.
DELIVER ROLE: cite this table when explaining the repo layout.
-->

## What this repo is

CleanDesk: a Tkinter desktop application for CIT 244 Python II, week 10. It
loads a CSV, flags data problems, lets the user correct them, searches and
filters by issue type, writes a cleaned copy, and exports records that still
need manual work to `failed_records.csv`.

The app is deliberately generic: it is optimized for employee data but must
not crash on a different CSV, a missing column, an unexpected column, blank
rows, or an empty file.

Current state: v0.4. The window opens, loads a CSV, shows the table,
reports schema notes, detects the full psd rule set, supports safe auto-fix,
Force Clean All, search/filter, cell editing, row deletion, cleaned-copy
save, and failed-row export. Force Clean infers names and emails, fills
medians and modes, normalizes formats, removes exact duplicates, and sends
unresolvable identity rows to failed records. The raw file becomes 1,031
cleaned rows with 0 issues and 5 failed rows. The next targets are final
packaging and the refreshed PDF.

The assignment prompt lives in `docjar/promptfromprofessor.md`.

## Ref protocol

- `STANDARDS.md` is the authority: layout, naming, code standards,
  versioning, results.md format, commits, deliverables, and test data.
- `AIREADTHIS.md` is the per-prompt checklist distilled from STANDARDS.md.
- `buildplan.md` is the stage-by-stage build order with done-when checks.
- `docjar/park.jones.psd.md` is the product contract. If code and psd
  disagree, stop and ask Jar.
- Test runs, failures, and fixes go to `results.md`.
- Every touched file gets a version comment and follows the vX.Y bump rules
  in STANDARDS.md section 4.
- Never fabricate the professor's voice, Jar's thoughts, or test results.
- Reference code precisely: `[file.py:line]` when pointing at behavior.
- Micro rules: no em dashes. No commits unless explicitly asked.
- Never modify `assignmentbin/` or `data/employee_data_raw.csv`.

## File roles

| File | Build role | Deliver role |
|------|------------|--------------|
| `STANDARDS.md` | authority for every code and doc decision | cited in the write-up |
| `AIREADTHIS.md` | per-prompt checklist | prompt discipline evidence |
| `AGENTS.md` | repo map and file ownership | layout explanation |
| `buildplan.md` | stage order, done-when checks, model handoff | appendix timeline |
| `dev-expectations.md` | professor's name/comments/test-doc rule | requirement checklist |
| `README.md` | run commands, module map, version notes | how to run the submitted app |
| `results.md` | real test log, newest first | full lifecycle evidence |
| `requirements.txt` | dependency policy, standard library only | grader environment note |
| `shell.nix` | Python with tkinter and pytest | reproduction command |
| `.gitignore` | keep caches and generated outputs out | clean submission |
| `docjar/park.jones.psd.md` | product contract filled before build | psd deliverable |
| `docjar/prompts.md` | chronological prompt log | session evidence |
| `docjar/promptfromprofessor.md` | assignment brief, read-only copy | requirement source |
| `docjar/notebin/wk10/park.jones.cleandeskwk10.md` | deliverable skeleton filled as stages land | main write-up |
| `docjar/notebin/wk10/imgbin/` | screenshots referenced by the write-up | screenshot evidence |
| `docjar/notebin/wk10/testfiles/` | fixtures and cleaned data for upload | test file evidence |
| `record_store.py` | CSV load, schema report, cleaned and failed writes | code review subject |
| `cleaning_rules.py` | issue model, detection rules, auto-fix rules | code review subject |
| `force_clean.py` | inference, fills, clamps, duplicate removal, CLI report | code review subject |
| `gui_app.py` | Tkinter view and controller, no cleaning logic | code review and screenshots |
| `park.jones.cleandesk.py` | thin entry point, name in filename | submitted app |
| `tests/conftest.py` | puts the project root on pytest's import path | reproduction evidence |
| `tests/test_record_store.py` | CSV edge cases and write safety | test evidence |
| `tests/test_cleaning_rules.py` | one test per rule and fixture count | test evidence |
| `tests/test_fixtures.py` | exact issue counts for the ten fixture files | test evidence |
| `tests/test_force_clean.py` | force-clean inference, fills, clamps, raw counts | test evidence |
| `tests/fixtures/README.md` | exact fixture contract and expected counts | test design evidence |
| `data/employee_data_raw.csv` | working copy of the input | baseline data sample |
| `data/README.md` | provenance and read-only rule | data safety note |

## Deliverables

| File | Format | Purpose |
|------|--------|---------|
| `park.jones.cleandesk.py` and modules | root, header docstring, version comment, type hints | the app itself |
| `docjar/park.jones.psd.md` | purpose, functional spec, data model, UI, test plan | program development specification |
| `docjar/notebin/wk10/park.jones.cleandeskwk10.md` + `.pdf` | skeleton in STANDARDS.md section 7 | main write-up |
| `docjar/prompts.md` | chronological prompt log | all prompts and AI responses |
| `docjar/notebin/wk10/imgbin/` | images | screenshots used in the write-up |
| `docjar/notebin/wk10/testfiles/` | CSV files | test inputs and final cleaned data |
| `results.md` | run-log format | full lifecycle test log |
| `README.md` | run cmds, module map, version notes | how to run and what changed |

## Migration / scaffold checklist

Do this in order, before building application features:

1. review `STANDARDS.md` and `AIREADTHIS.md`, adjust with Jar if anything is
   wrong for this repo
2. confirm `shell.nix` provides Python with tkinter and pytest
3. confirm `.gitignore` excludes caches and generated cleaning outputs
4. fill `docjar/park.jones.psd.md` with Jar before writing feature code
5. create a skeleton `results.md` with no fake runs
6. keep `README.md` current as modules land
7. `git init` only if Jar asks, then a baseline commit like
   `project: standards + agents + buildplan + scaffold`
8. stop and confirm the next buildplan stage with Jar before changing data
   rules. Scaffolding and standards come first.
