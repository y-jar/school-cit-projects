# README - ASDSS (Auto Sales Decision Support System)

CIT 244 Python II, week 9. Flask + SQLite + Chart.js decision support tool
for regional auto dealership sales data.

<!-- version: 1.5 -->

## Status

v1.6: dashboard charts live. The view renders four Chart.js charts and
stat cards from the JSON API, with location/model/year filters wired to
re-fetch and redraw through a destroy-first guard.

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
| `service.py` | query layer: owns all read SQL and the SMA + linear-regression forecast; json-ready dicts out |
| `app.py` | flask app: `/` view, `/api/summary`, `/api/trends`, `/api/top-models`, `/api/top-locations`, `/api/forecast`, `/api/health`; query params to Filters objects only, no logic |
| `templates/base.html` | high-contrast layout, sidebar nav, vendored Chart.js script tag |
| `templates/dashboard.html` | dashboard view (extends base), empty at frame stage |
| `static/css/style.css` | high-contrast theme: sidebar, stat cards, chart cards, filter bar |
| `static/js/app.js` | dashboard behavior: fetches API json, draws 4 charts with destroy-before-redraw, wires filters and error banner |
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
- v1.5: analytical API. Six endpoints with shared filters
  (location/model/from/to), SMA + regression forecast (slope 2.46/mo on
  this dataset), health report with missing months and 3-sigma outliers.
- v1.6: dashboard charts. app.js draws trends, top-models, top-locations,
  forecast (dashed projection + SMA overlays) from API json; filter
  dropdowns populate from the rankings; every redraw destroys the old
  Chart first. Verified page/assets 200 and filtered API subsets.
