# AGENTS.md - ASDSS (CIT 244 wk9)

<!-- version: 1.2 -->

## What this repo is

ASDSS: an automated sales decision support system for CIT 244 Python II, week 9. It is a Flask-based web application that uses SQLite to provide insights on regional sales, location/model performance, seasonality, and forecasting. Built through v0.1; see `README.md` for commands and the module map.

The assignment notes live in `docjar/park.jones.psd.md`.

## Ref protocol

- `STANDARDS.md` is the authority for this repo: layout, naming,
  code standards, versioning, results.md format, commits, and deliverables.
- `AIREADTHIS.md` is the per-prompt checklist distilled from STANDARDS.md.
- All output deliverables go to `docjar/notebin/wk9/`. Test runs, including
  failures and fixes, go to `results.md` in the run-log table format.
- Every touched file gets a version comment and follows the vX.Y bump rules
  in STANDARDS.md section 4.
- Never fabricate the professor's voice, Jar's thoughts, or test results.
- Jar's thoughts go into `[AI INPUT]` placeholders in results.md as drafts.
- Reference code precisely: `[file.py:line]` when pointing at behavior.
- Micro rules: no em dashes. No commits unless explicitly asked.

## Deliverables

| File | Format | Purpose |
|------|--------|---------|
| `app` .py source(s) | root, header docstring + version comment, type hints | the app itself, submitted to the professor |
| `docjar/park.jones.psd.md` | psd template (purpose, description, inputs, outputs, data model, test plan) | program development specification, filled before building |
| `docjar/notebin/wk9/park.jones.asdsswk9.md` + same-named `.pdf` | skeleton in STANDARDS.md section 7 | main write-up: code review, thoughts, screenshots, test summary, limitations |
| `docjar/notebin/wk9/prompts.md` | chronological prompt log | all prompts and AI responses for the week |
| `docjar/notebin/wk9/imgbin/` | images | screenshots used for the deliverable |
| `results.md` | run-log format in STANDARDS.md section 5 | full life-cycle test log, current versions at the top |
| `README.md` | run cmds, module map, per-version features | how to run and what changed |

## Migration / scaffold checklist

Do this in order, before any planning of the app itself:

1. review `STANDARDS.md` and `AIREADTHIS.md`, adjust with Jar if anything is
   wrong for this repo
2. adapt `requirements.txt` to the app's dependencies (pandas, numpy, flask, etc.)
3. write `.gitignore` from scratch (caches, `__pycache__/`, `.pytest_cache/`,
   runtime data files, secrets/API-key files, `dealer.db`)
4. create `docjar/park.jones.psd.md` from the psd template and fill it in
   with Jar (purpose, inputs, outputs, data model, test plan)
5. create a skeleton `results.md` (header line only, no fake runs)
6. create a stub `README.md` (commands and module map filled as modules land)
7. `git init`, then a baseline commit like
   `project: standards + aireadthis + agents + scaffold`
   (only when Jar asks)
8. stop and plan the app with Jar. Scaffolding and standards come first;
   writing app code is out of scope until the psd and a plan are agreed on.

