# README - ASDSS (Auto Sales Decision Support System)

CIT 244 Python II, week 9. Flask + SQLite + Chart.js decision support tool
for regional auto dealership sales data.

<!-- version: 1.1 -->

## Status

v1.0 scaffold: standards, environment files, psd, and docs in place. No app
modules yet.

## Run

```bash
# not runnable yet: app modules land in the build stages
# note: plain `python3 -m venv` fails on this box (repo path contains a colon)
# so the venv is created with uv; deps are already pinned in requirements.txt
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
# flask commands, once app.py lands:
.venv/bin/python build_db.py
.venv/bin/flask --app app run --debug
```

## Module map

| Module | Responsibility |
|--------|----------------|
| (none yet, filled as modules land) | |

## Per-version features

- v1.0: scaffold. requirements.txt, .gitignore, README stub, psd filled,
  results.md log started, prompts.md opened. Layout kept flat per
  STANDARDS.md section 1.
