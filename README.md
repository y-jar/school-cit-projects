# README - ASDSS (Auto Sales Decision Support System)

CIT 244 Python II, week 9. Flask + SQLite + Chart.js decision support tool
for regional auto dealership sales data.

<!-- version: 1.9 -->

## Status

v1.10: bug-fix round. Year-range filters now mean whole years
(from=2026&to=2026 covers Jan-Dec 2026), empty filtered views degrade to
a dashboard banner instead of a 500, and an HTTP-layer regression suite
(11 tests total) pins both. Database restored to the pristine 1,650.

## Run

```bash
# note: plain `python3 -m venv` fails on this box (repo path contains a colon)
# so the venv is created with uv; deps are already pinned in requirements.txt
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python build_db.py
.venv/bin/python -m pytest -v
.venv/bin/flask --app app run --debug   # then open http://localhost:5000 (/import, /health, /export/csv live)
```

## Module map

| Module | Responsibility |
|--------|----------------|
| `build_db.py` | csv validation + idempotent sqlite ingestion into dealer.db; `validate_and_import()` is the single source of import logic (append / overwrite / replace_all modes) |
| `service.py` | query layer: owns all read SQL and the SMA + linear-regression forecast; json-ready dicts out; `fetch_health()` accepts an external connection for testing |
| `app.py` | flask app: `/` view, six `/api/*` endpoints, `GET/POST /import` (reuses validate_and_import), `GET /health` page, `GET /export/csv` of the filtered view; query params to Filters objects only, no logic |
| `tests/test_queries.py` | pytest suite hitting the db directly through the service layer; the mutating outlier test runs on a tmp db copy |
| `tests/test_api_filters.py` | HTTP-layer suite on the flask test client: year-range semantics, empty-view graceful payloads |
| `templates/base.html` | high-contrast layout, sidebar nav, vendored Chart.js script tag |
| `templates/dashboard.html` | dashboard: four stat cards, four charts, filter bar + export controls (extends base) |
| `templates/import.html` | upload form with file input, Overwrite and Replace-all checkboxes, flash summaries |
| `templates/health.html` | data health report: counts, coverage, missing-months table, outlier table |
| `static/css/style.css` | high-contrast theme: sidebar, stat cards, chart cards, filter bar, import form |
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
- v1.7: import UI. /import uploads reuse validate_and_import() with
  append (dedup), overwrite (OR REPLACE), and replace_all (wipe + reload)
  modes; flash shows the added / skipped / rejected summary; sessions get
  a dev-fallback SECRET_KEY. All modes curl-verified.
- v1.8: data health + exports. /health completeness and outlier tables,
  /export/csv of the active view (attachment), filter-bar Export CSV/PNG
  controls. Synthetic 100-unit row flagged on the low-volume pair, then
  removed; db verified back to 1650 rows.
- v1.9: verification suite. 8 direct-db tests per the psd test plan
  (1650 rows, Lexington-53, rankings, filtered Q1, pristine health,
  tmp-copy synthetic outlier flagged); one real Row-factory bug found and
  fixed along the way. .pytest_cache gitignored.
- v1.10: bug fixes from browser testing. Bare-year from-bound means
  January (whole-year filtering restored), forecast on an empty filtered
  view returns an error payload consumed by the dashboard banner, and
  tests/test_api_filters.py adds 3 regression tests (11 total). db
  restored to pristine 1650 after the fixture demo.
