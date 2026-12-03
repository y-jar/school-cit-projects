# AGENTS.md - AssetVault (CIT 244 wk13)

<!-- version: 0.1 -->

<!--
MODEL INSTRUCTION
This file tells you what the repo is and which file owns which job.
BUILD ROLE: read the file-role table before touching a module.
DELIVER ROLE: cite this table when explaining the repo layout.
-->

## What this repo is

AssetVault: a unified IT asset inventory system for CIT 244 Python II, week
13. It consolidates legacy computer, printer, and server spreadsheets into one
portable JSON inventory and provides two separate applications on top of that
inventory:

1. a data conversion utility that loads one or more CSV files, validates
   every row, normalizes values, records provenance, and writes
   `inventory.json`
2. an inventory management GUI that loads, searches, adds, edits, deletes,
   and saves the inventory, and shows statistics
3. a benchmarking application that measures several search and sort
   algorithms against the saved inventory at several record counts

A shared module, `asset_core.py`, owns the schema, normalization, validation,
provenance, and collision rules so the converter, the GUI, and the benchmark
app do not duplicate them.

The assignment prompt lives in `provided.info/prompt.professor.md` and is
read-only. The sample input files live in `provided.info/inventory.provided/`
and are also read-only.

Current state: v0.1 scaffold. The authority docs, the product specification,
the build plan, and the per-stage prompt-log standard are in place. No
application code, generated data, or tests exist yet.

## Ref protocol

- `STANDARDS.md` is the authority: layout, naming, code standards,
  versioning, prompt logging, results logging, commits, deliverables, and
  test data.
- `AIREADTHIS.md` is the per-prompt checklist distilled from STANDARDS.md.
- `buildplan.md` is the stage-by-stage build order with done-when checks.
- `docs/devnotes/park.jones.assetvault.psd.md` is the product contract. If
  code and psd disagree, stop and ask Jar.
- Every stage gets one word-for-word prompt log at `ai.log/stgN.md`. The log
  starts with the stage description and purpose, then records each prompt and
  an accurate response summary.
- Test runs, failures, and fixes go to `results.md`.
- Every touched file gets a version comment and follows the version bump
  rules in STANDARDS.md.
- Never fabricate the professor's voice, Jar's thoughts, test results, or
  model output.
- Reference code precisely: `[file.py:line]` when pointing at behavior.
- Micro rules: no em dashes. No commits unless explicitly asked.
- Never modify `provided.info/`.

## File roles

| File | Build role | Deliver role |
|------|------------|--------------|
| `STANDARDS.md` | authority for every code and doc decision | cited in the write-up |
| `AIREADTHIS.md` | per-prompt checklist | prompt discipline evidence |
| `AGENTS.md` | repo map and file ownership | layout explanation |
| `buildplan.md` | stage order, done-when checks, model handoff | appendix timeline |
| `dev-expectations.md` | professor's name/comments/test-doc rule | requirement checklist |
| `README.md` | run commands, module map, version notes | how to run the submitted apps |
| `results.md` | real test log, newest first | full life-cycle evidence |
| `requirements.txt` | dependency policy, standard library first | grader environment note |
| `shell.nix` | Python with tkinter, pytest, matplotlib | reproduction command |
| `.gitignore` | keep caches and generated outputs out | clean submission |
| `docs/devnotes/park.jones.assetvault.psd.md` | product contract filled before build | psd deliverable |
| `docs/deliverables/` | final write-up, PDF, and test files | graded submission |
| `ai.log/stg1.md`, `stg2.md`, ... | one word-for-word prompt log per stage | session evidence |
| `provided.info/prompt.professor.md` | assignment brief, read-only copy | requirement source |
| `provided.info/inventory.provided/*.csv` | professor's sample inputs, read-only | schema evidence |
| `asset_core.py` (planned) | shared schema, normalization, validation, provenance, collisions | code review subject |
| `inventory_store.py` (planned) | JSON load and save, dict plus order list | code review subject |
| `convert_app.py` (planned) | multi-file CSV to JSON conversion and quarantine report | code review subject |
| `gui_app.py` (planned) | Tkinter inventory manager, no schema rules | code review and screenshots |
| `benchmark_app.py` (planned) | search and sort benchmark harness and reports | code review subject |
| `generate_test_data.py` (planned) | deterministic synthetic CSV generator | test data evidence |
| `park.jones.assetvault.py` (planned) | thin GUI entry point, name in filename | submitted app |
| `tests/` (planned) | pytest suite and fixtures | reproduction evidence |
| `data/` (planned) | generated inputs and working inventory outputs | generated data, not source |

## Deliverables

| File | Format | Purpose |
|------|--------|---------|
| `park.jones.assetvault.py` and modules | root, header docstring, version comment, type hints | the applications |
| `docs/devnotes/park.jones.assetvault.psd.md` | schema, data model, UI, benchmark plan, test plan | program development specification |
| `docs/deliverables/park.jones.assetvaultwk13.md` + `.pdf` | skeleton in STANDARDS.md section 7 | main write-up |
| `ai.log/stgN.md` | chronological, word-for-word prompt logs | all prompts and AI responses |
| `docs/deliverables/testfiles/` | CSV and JSON files | test inputs and final inventory |
| `results.md` | run-log format | full lifecycle test log |
| `README.md` | run commands, module map, version notes | how to run and what changed |

## Migration / scaffold checklist

Do this in order, before building application features:

1. review `STANDARDS.md` and `AIREADTHIS.md`, adjust with Jar if anything is
   wrong for this repo
2. confirm `shell.nix` provides Python with tkinter, pytest, and matplotlib
3. confirm `.gitignore` excludes caches and generated inventory outputs
4. fill `docs/devnotes/park.jones.assetvault.psd.md` with Jar before writing
   feature code
5. create a skeleton `results.md` with no fake runs
6. create `ai.log/stg1.md` and log the scaffold prompt word for word
7. keep `README.md` current as modules land
8. `git init` only if Jar asks, then a baseline commit like
   `project: standards + agents + buildplan + scaffold`
9. stop and confirm the next buildplan stage with Jar before changing schema
   rules. Scaffolding and standards come first.
