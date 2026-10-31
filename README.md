# README - ASDSS (Auto Sales Decision Support System)

CIT 244 Python II, week 9. Flask + SQLite + Chart.js decision support tool
for regional auto dealership sales data.

<!-- version: 1.3 -->

## Status

v1.4: flask frame live. `GET /` serves the styled dashboard shell with the
sidebar and locally vendored Chart.js. Data layer (v1.3) feeds it in later
stages via the API and import routes.

## Run

```bash
# note: plain `python3 -m venv` fails on this box (repo path contains a colon)
# so the venv is created with uv; deps are already pinned in requirements.txt
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python build_db.py
.venv/bin/flask --app app run --debug   # then open http://localhost:5000
```

## Module map

| Module | Responsibility |
|--------|----------------|
| `build_db.py` | csv validation + idempotent sqlite ingestion into dealer.db; `validate_and_import()` is the single source of import logic (reused by the Flask import route) |
| `app.py` | flask app shell; `/` renders the dashboard view |
| `templates/base.html` | high-contrast layout, sidebar nav, vendored Chart.js script tag |
| `templates/dashboard.html` | dashboard view (extends base), empty at frame stage |
| `static/css/style.css` | high-contrast theme: sidebar, stat cards, chart cards |
| `static/vendor/chart.umd.min.js` | vendored Chart.js v4.6.1, local, no CDN |


## Per-version features

- v1.0: scaffold. requirements.txt, .gitignore, README stub, psd filled,
  results.md log started, prompts.md opened. Layout kept flat per
  STANDARDS.md section 1.
- v1.3: data layer. `data/sales.csv` tracked in git, `build_db.py` ingests
  into `dealer.db` (ignored), validation factors into
  `validate_and_import()`, reruns skip on exact insert counts.
- v1.4: flask frame. `app.py` `/` route, `base.html` + `dashboard.html`,
  local Chart.js wiring, high-contrast CSS. Verified: `/`, css, vendored js
  all HTTP 200.
