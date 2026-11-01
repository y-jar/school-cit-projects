# Auto Sales Decision Support System (ASDSS): Week 9 Deliverable

<!-- version: 1.1 -->

## 1. Header block

| Field | Value |
|---|---|
| Course / week | CIT 244: Python II, week 9 |
| Student | Park, Jones |
| Project | ASDSS: Auto Sales Decision Support System |
| Versions covered | v1.0 scaffold through v1.10 bug-fix round |
| Date | 2026-11-01 |
| AI used | GLM (via opencode CLI) |
| Environment | Python 3.14.6 (uv-managed venv, pinned in requirements.txt), Flask 3.1.3, pandas 3.1.0, numpy 2.5.4, pytest 9.2.0, sqlite3 (stdlib), Chart.js 4.6.1 vendored locally |

## 2. Table of contents

1. Header block
2. Table of contents
3. Overview
4. Code review
  4.1 Data layer (build_db.py)
  4.2 Flask frame (app.py, base.html, style.css)
  4.3 Query layer (service.py)
  4.4 API endpoints (app.py)
  4.5 Frontend charts (app.js, dashboard.html)
  4.6 Import UI (import.html, build_db.py modes)
  4.7 Data health and exports (health.html, export/csv)
  4.8 Verification suite (tests/test_queries.py)
  4.9 Browser-testing fixes (year-range semantics, empty-view guard)
5. Thoughts and prompt timeline
6. Screenshots and testing
7. Test results summary
8. Limitations and reflection
9. Appendix: pytest output, problems and fixes, files touched

## 3. Overview

This round took the professor's one-line brief ("I need something useful from
this data") through a full build cycle: a filled program development
specification, a flat-repo scaffold, and nine build stages verified as they
landed, plus one bug-fix round triggered by browser testing. The result is a
portable Flask + SQLite + Chart.js decision support dashboard over the Ford
dealership workbook csv: idempotent import with a three-way added / skipped /
rejected summary, six analytics endpoints, four redraw-safe charts with
location / model / year-range filters, a synthetic data-health module, and an
11-test suite split between direct database facts and HTTP-layer behavior.

Test count movement: 0/0 at scaffold (v1.0) to 11/11 at v1.10, with every run
and every failure logged in results.md across eight run sections. The
post-suite browser session reported a real 500 (year-range forecast) that
the suite could not see; it drove v1.10 and is archived in 4.9 below.

## 4. Code review

### 4.1 Data layer: build_db.py

[build_db.py] owns ingestion and the schema. The `sales` table carries
`UNIQUE(year, month, location, model)` on top of an autoincrement id, which
is the whole design bet: dedup becomes the database's job, first run inserts
all 1,650 csv rows and reruns skip them with zero application logic.
`validate_and_import(csv_path, conn, mode="append")` is deliberately the one
factored function for validation: the Flask import route imports this exact
function (a buildplan constraint) rather than growing a second validation
copy. Validation reads with `dtype=str, keep_default_na=False` so bad
numerics fail loudly instead of becoming silent NaNs (a csv contract trap).
It returns a counts dict and reports up to five rejection samples with line
numbers. Three modes: append (`INSERT OR IGNORE`), overwrite
(`INSERT OR REPLACE`: an existing key takes the uploaded value), and
replace_all (delete, then load). CLI entry stays append-only so reruns are
idempotent by default.

### 4.2 Flask frame: app.py, templates/base.html, static/css/style.css

[app.py] is a bare Flask app with the `/` route; [templates/base.html] holds
the persistent sidebar (Dashboard, Import, Data Health) whose active state
follows `request.endpoint`, and the locally vendored Chart.js script tag, no
CDN anywhere, which keeps the app offline-portable for grading. Verified by
byte-count: `GET /static/vendor/chart.umd.min.js` returned exactly the
210,082-byte vendored file. [static/css/style.css] defines the high-contrast
theme (dark panels, cyan accent) from custom properties, plus stat-card,
chart-card, filter bar, and health-table styles.

### 4.3 Query layer: service.py

[service.py] owns every read query so routes stay logic-free (view calls
service, per the layering standard). `_build_and_query()` composes filtered
WHERE clauses from a `Filters` dataclass (location, model, from_idx, to_idx)
with parameterized SQL only; month bounds are a single monotone index
(`year * 12 + (month - 1)`), which keeps range comparisons trivial.
`build_forecast()` produces the 3-month and 12-month rolling SMAs and a
`numpy.polyfit` linear projection extended 12 months past the last observed
month, labeled "based on N months of history". `fetch_health()` computes
missing months per (location, model) pair by set difference and flags
outliers beyond 3 population sigmas via pandas groupby transforms; it takes
an optional connection so tests can run on a db copy. One honest fix inside
this file: the first draft had a double WHERE composition bug and stale
branches caught in review, deleted before the first run.

### 4.4 API endpoints: app.py

Six routes: `/api/summary`, `/api/trends`, `/api/top-models`,
`/api/top-locations`, `/api/forecast`, `/api/health`, each one service call
plus `jsonify`. Filter parsing lives in the controller
(`_filters_from_args()`): "YYYY" or "YYYY-MM" accepted, unparsable values
degrade to no bound rather than a 500. Verified against independent math:
trends matched a manual pandas groupby sum (66 groups, 34,208 total), and
the forecast slope (2.46 units/month) reproduced exactly by an offline
numpy fit.

### 4.5 Frontend charts: static/js/app.js, templates/dashboard.html

[static/js/app.js] fetches the API and draws trends, top-models,
top-locations, and forecast (dashed projection + SMA overlays). Two design
points worth defending: `resetChart()` destroys the previous Chart instance
before every redraw (the silent-filters gotcha), placed there from the
first version; and filter dropdowns populate from the rankings endpoints so
they can never drift from the data. Review caught a Chart.js v4 trap before
it shipped: a dataset shorter than the label list starts at index 0, so the
dashed projection needed null padding to begin at the last observed month.
Errors surface in a banner, not a blank page.

### 4.6 Import UI: templates/import.html, app.py /import

`GET /import` renders the upload form with Overwrite and Replace-all
checkboxes (psd 2.1); `POST /import` saves to a temp file and calls
`validate_and_import()` verbatim, flashing a bold
added / skipped / rejected summary and redirecting (PRG pattern).
Empirically through the real route: re-upload of the source csv gave
0 / 1650 / 0, a crafted 10-row file (1 duplicate + 1 bad month) gave
8 / 1 / 1, overwrite gave 1,650 writes, replace-all wiped and reloaded.
The fixture `tests/fixtures/import_test_partial.csv` hits all three
counts at once (4 / 1 / 3).

### 4.7 Data health and exports: templates/health.html, /export/csv

[templates/health.html] renders the completeness and outlier tables
server-side. The psd synthetic test produced the round's best lesson: a
100-unit seed on high-volume Lexington/F-Series did NOT flag, because the
row inflates its own pair mean and sigma (threshold 106.6 > 100); on the
low-volume Lexington/Mustang pair (threshold 44.3) it flags, which is the
operationally meaningful case. Exports: `/export/csv` streams exactly the
current filtered view (verified: Lexington-only contained zero off-filter
rows), and the filter bar's PNG button downloads the live trend chart via
`chart.toBase64Image()`.

### 4.8 Verification suite: tests/test_queries.py

Eight tests hit the dealer.db directly through the service layer, one per
psd section 5 fact: 1,650 rows; Lexington/F-Series 2021/1 = 53; F-Series
tops models; Lexington tops locations; filtered Q1 = 53/57/61; pristine
health clean and consistent; and the synthetic outlier test, which copies
the db to tmp, seeds 100 units, and asserts the exact flagged entry, so
the real database is never mutated by a test run (re-verified by count
afterward). The suite caught a real bug it was the only thing able to
catch: a plain-connection db copy without the Row factory broke name-based
row indexing, fixed by positional unpacking in `fetch_health()`.

### 4.9 Browser-testing fixes: year-range semantics, empty-view guard

Park, Jones's post-suite browser session was logged in `error log.md` (its content
is archived here; the scratch file was deleted once in). Two things it
captures:

- The dashboard behaved normally on stacked filters until the from-year
  equaled the to-year: with the year range set to 2026 to 2026, every
  endpoint returned 200 except the forecast, which returned HTTP 500. The
  Flask traceback pins it to `service.build_forecast()`,
  `IndexError: list index out of range` on `history[0]`. The log's
  comparison row (`from=2025`, HTTP 200) shows the failure needed an empty
  filtered view to surface.
- Two stacked defects caused it: a bare-year `from` bound mapped to
  December of that year (the `month_bound` helper defaulted month 12 for
  both bounds), so `from=2026&to=2026` silently excluded January through
  November 2026 and produced an empty history list; and nothing guarded
  `build_forecast()` against an empty history, turning silent filter
  wrongness into a visible 500.

The v1.10 round fixed both halves independently. `app.py` (bumped to 1.4):
the `from` bound now defaults to January so a bare year means the entire
year, while the `to` bound keeps December. `service.py` (bumped to 1.3):
an empty filtered view returns a graceful payload
(`{"error": "No data matches the selected filters, nothing to forecast."}`)
instead of crashing. `static/js/app.js` (bumped to 1.2) consumes that
payload into the dashboard's error banner and skips the chart draw. A new
HTTP-layer suite, `tests/test_api_filters.py` (v1.0), pins both behaviors
on the Flask test client and grew the full suite to 11 tests. Park, Jones
re-tested in the browser and confirmed the year-to-year filter renders.

## 5. Thoughts and prompt timeline

1. Data layer. The UNIQUE-composite-key choice paid for itself on run one:
   exact counts with no dedup code. Appendix logs the one external check
   failure that found nothing wrong with the app.
2. Frame. Chart.js vendoring was verified by byte count, not by
   assertion: the app demonstrably serves the identical file offline.
3. Query layer. The draft-and-rewrite pass over service.py caught four
   defects (double WHERE, stale branches, dead masks, wrong second polyfit)
   before they could run; process saved the debugging session.
4. Endpoints. Every endpoint got curl evidence plus one independent
   cross-check (pandas sums, offline polyfit). The 53/57/61 known values
   from the psd passed through the whole stack unchanged.
5. Frontend. The null-padding catch would have looked plausible on screen
   with completely wrong x-axis placement; visual sanity cannot replace
   knowing the drawing semantics. No JS engine exists on this machine, so
   verification was structural plus HTTP-level, and screenshots carried
   the behavioral proof.
6. Import UI. Two real failures on first run: the missing SECRET_KEY
   crash (flash rides on the session) and, more interesting, curl -L
   silently dropping the session cookie so flashes looked absent. Both
   documented with fixes. The column-order fixture error was mine, not the
   app's, and is logged that way.
7. Health and exports. The 3-sigma test measuring a pair against its own
   inflated self is a genuinely non-obvious property; the psd's "e.g. 100"
   example does not flag everywhere it claims, and the deviation is logged.
8. Tests. Eight facts, one real bug found (Row factory), isolation proven
   by count. The known year-filter bug (section 4.9) was found by Park, Jones in
   browser testing right after, the exact bug class this suite could not see.
9. Fixes. The reported 500 decomposed into two stacked defects: a wrong
   lower bound creating empty views, and a missing guard converting them
   into a crash. Fixing only the guard would have hidden the filter bug
   behind pretty banners forever; fixing only the bound would still 500 on
   genuinely empty views. Both got named regression tests so a future
   regression fails visibly instead of surfacing as a mystery screenshot.
   The stale database (4 fixture-demo rows persisting past the demo) was
   restored in the same round: a drifty database is precisely what makes
   later sessions doubt their own expected values.

## 6. Screenshots and testing

All in `docjar/notebin/wk9/imgbin/`, chronological:

![Monthly sales trend chart, unfiltered (66 months)](imgbin/03-trends.png)

![Full dashboard: stat cards, all four charts, filter bar](imgbin/dashboard-visual-test.png)

![Location = Lexington applied: every chart visibly narrowed](imgbin/filtered-results.png)

![First import upload through the browser](imgbin/import-test.png)

![Repeat import session (partial fixture)](imgbin/import-test-2.png)

![Data health page, pristine dataset report](imgbin/health.png)

![Health page after the partial import](imgbin/datahealth-after-importTest.png)

![Post-fix verification: 2026-to-2026 year range renders all charts](imgbin/bugfix.png)

Terminal-stage evidence is pasted as text rather than screenshotted (per
Park, Jones's call): the import engine's 1,650-then-skip sequence and the green
pytest output both live in the appendix, and are reproducible with the
commands in 9.4.

## 7. Test results summary

| Version | Date | What it added | Result | Runner |
|---|---|---|---|---|
| v1.2 | 2026-10-31 | scaffold + environment check | 0/0 (no tests yet) | env checks |
| v1.3 | 2026-10-31 | data layer | 3/3 | `.venv/bin/python build_db.py` |
| v1.4 | 2026-10-31 | flask frame | 4/4 | curl page + assets |
| v1.5 | 2026-10-31 | analytics API | 9/9 | curl endpoints + cross-checks |
| v1.6 | 2026-10-31 | dashboard charts + filters | 8/8 | curl + structure check |
| v1.7 | 2026-10-31 | import UI + mode flags | 9/9 | curl upload sessions |
| v1.8 | 2026-10-31 | health page + exports | 10/10 | curl page/api/export |
| v1.9 | 2026-10-31 | verification suite + import fixture | 9/9 | `pytest -v` |
| v1.10 | 2026-11-01 | year-bound fix, empty-view guard, HTTP tests | 11/11 | `pytest -v` |
| Total | | | 63/63 | |

## 8. Limitations and reflection

Worked well: the single-source-of-truth rules (one validation function, one
query composer, one filter parser) kept six endpoints and two upload paths
consistent; every stage was verified the moment it landed; the results log
grew failures and fixes, not just green rows.

Fixed and closed this round: the year-range filter semantics and the
empty-view forecast 500 (section 4.9), and the database drift from the
fixture demo (restored to the pristine 1,650, re-verified).

Remaining known gaps:

- Quarterly and yearly trend aggregation (psd 2.2 granularity toggle) is
  not yet implemented; trends are monthly only.
- PNG export covers the trends chart, not all four.
- The development server and dev fallback SECRET_KEY are teaching-grade;
  neither is production behavior and neither pretends to be.
- No JavaScript engine exists on the build machine, so app.js verification
  is structural plus HTTP-level; the screenshots carry the behavioral proof.

Reflection: the highest-value process habits this round were (a) reading
every generated line before running anything, which caught the double-WHERE
and double-polyfit defects before they could waste a run, (b) verifying
with independent math whenever the answer is a number, and (c) writing the
database contract down in one place (the schema's UNIQUE key) so
application logic stays dumb. If done differently, I would add the pytest
suite earlier: it found in one run the exact connection-diversity bug that
three stages of curl checks could not see, and the earlier it exists, the
longer it pays.

## 9. Appendix

### 9.1 pytest output (final state, v1.10)

```text
$ .venv/bin/python -m pytest -v
cachedir: .pytest_cache
rootdir: /home/jar/kilnjar/vaults-jar/school/fall 2026/CIT 244: Python II/wk9
collecting ... collected 11 items

tests/test_api_filters.py::test_year_range_covers_whole_year PASSED      [  9%]
tests/test_api_filters.py::test_forecast_on_year_range_renders_without_error PASSED [ 18%]
tests/test_api_filters.py::test_forecast_on_empty_view_is_graceful PASSED [ 27%]
tests/test_queries.py::test_database_row_count PASSED                    [ 36%]
tests/test_queries.py::test_known_value_lexington_fseries_2021_01 PASSED [ 45%]
tests/test_queries.py::test_fseries_is_top_model PASSED                  [ 54%]
tests/test_queries.py::test_lexington_is_top_location PASSED             [ 63%]
tests/test_queries.py::test_filtered_trends_q1_lexington_fseries PASSED  [ 72%]
tests/test_queries.py::test_pristine_health_is_clean PASSED              [ 81%]
tests/test_queries.py::test_pristine_health_totals PASSED                [ 90%]
tests/test_queries.py::test_synthetic_outlier_flagged_on_db_copy PASSED  [100%]

============================== 11 passed in 0.20s ===============================
```

Two runs failed on the road to the pass above (see 9.2): the Row-factory
TypeError in v1.9's first run, and the browser-reported 500 that v1.10's
regression tests now pin.

### 9.2 Problems and fixes

| Where | Symptom | What went wrong | Fix |
|---|---|---|---|
| service.py draft | stale double-WHERE composition in two fetchers | first-draft string surgery | one `_build_and_query()` composer, rewrite |
| api stage shell | `pkill -f "flask --app app"` killed the tool shell itself | pattern matched its own command line | bracket trick `ap[p]`; startup text kept out of the same command |
| import first run | every POST: `RuntimeError: The session is unavailable because no secret key was set` | flash() needs sessions | dev fallback SECRET_KEY, env override |
| import curl checks | flashes appeared absent despite 302 + 200 pairs | plain `-L` does not resend the session cookie | `-c`/`-b` cookie jar |
| import fixture | dup row counted rejected (8/0/2, expected 8/1/1) | fixture hand-wrote location-first column order | corrected fixture; app behavior was right |
| health synthetic test | 100-unit seed not flagged on Lexington/F-Series | row inflates its own pair mean + 3 sigma | moved seed to low-volume pair (threshold 44.3), flagged; design lesson logged |
| verification suite | `TypeError: tuple indices ... not str` on db copy | missing Row factory on plain connection | positional unpacking in `fetch_health()` |
| browser testing (Park, Jones) | `/api/forecast?from=2026&to=2026` HTTP 500 | year-only "from" maps to December; empty history crashes forecast builder | January-of-year lower bound + empty-view error payload (v1.10), pinned by tests/test_api_filters.py |

### 9.3 Files touched

| File | Version comment | Responsibility |
|---|---|---|
| build_db.py | 1.1 | ingestion, schema, validate_and_import (append/overwrite/replace_all) |
| service.py | 1.3 | query layer, forecast math (empty-view guard), health report |
| app.py | 1.4 | views, six API endpoints, import routes, csv export, year-bound semantics |
| tests/test_queries.py | 1.0 | 8 direct-database facts per the psd test plan |
| tests/test_api_filters.py | 1.0 | 3 HTTP-layer regression tests (year ranges, empty views) |
| static/js/app.js | 1.2 | dashboard runtime: charts, filters, exports, error banner |
| templates/base.html | 1.3 | layout, sidebar, local script tags |
| templates/dashboard.html | 1.2 | dashboard view |
| templates/import.html | 1.0 | upload form + flash target |
| templates/health.html | 1.0 | health report view |
| static/css/style.css | 1.3 | high-contrast theme |
| static/vendor/chart.umd.min.js | vendored | Chart.js 4.6.1 (no CDN) |
| tests/fixtures/import_test_partial.csv | fixture | 4 added / 1 skipped / 3 rejected demo file |
| requirements.txt | 1.1 | frozen environment pins |
| README.md | 1.9 | run commands, module map, per-version features |
| results.md | 1.10 | eight-run life-cycle log with failures |

### 9.4 Reproduction commands

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python build_db.py          # first run: 1,650 inserted; rerun: skipped
.venv/bin/python -m pytest -v         # 8 passed
.venv/bin/flask --app app run --debug # dashboard, /import, /health, /export/csv
```
