# README - ASDSS (Auto Sales Decision Support System)

CIT 244 Python II, week 9. Flask + SQLite + Chart.js decision support tool
for regional auto dealership sales data.

<!-- version: 1.2 -->

## Status

v1.3: data layer live. Import engine (`build_db.py`) loads data/sales.csv
into dealer.db, idempotent reruns verified.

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
| `build_db.py` | csv validation + idempotent sqlite ingestion into dealer.db; `validate_and_import()` is the single source of import logic (reused by the Flask import route) |
| `static/vendor/chart.umd.min.js` | vendored Chart.js v4.6.1, local, no CDN |

## Per-version features

- v1.0: scaffold. requirements.txt, .gitignore, README stub, psd filled,
  results.md log started, prompts.md opened. Layout kept flat per
  STANDARDS.md section 1.
- v1.3: data layer. `data/sales.csv` tracked in git, `build_db.py` ingests
  into `dealer.db` (ignored), validation factors into
  `validate_and_import()`, reruns skip on exact insert counts.
