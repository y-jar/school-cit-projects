<!-- 
ARCHIVED HISTORY - REFERENCE ONLY
The following section contains the historical log from the previous project (devdesk). 
A new build model should use this as a template for understanding the required progression, 
versioning, and failure/fix documentation format. 
As the ASDSS project progresses, the current active log at the top of this file 
should be updated with new versions, and this archived section should grow 
to encompass the historical lifecycle of the current application.
-->

# ASDSS Test Results Log

<!-- version: 1.10 -->

Version: v1.10 | Latest run: 2026-11-01 | Runner: `.venv/bin/python -m pytest -v` | 11/11 passed

## v1.10 run - 2026-11-01 (latest, 11/11 passed)

This version fixed the bug reported in Jar's browser testing (error
log.md) and restored the database. Three changes: `app.py` bumped to 1.4
(a bare-year `from` bound now defaults to January instead of December, so
`from=2026&to=2026` covers all of 2026 rather than silently excluding
it), `service.py` bumped to 1.3 (`build_forecast()` returns a graceful
error payload for an empty filtered view instead of an IndexError 500),
and `static/js/app.js` bumped to 1.2 (the dashboard consumes
`forecast.error` into the banner and skips the chart draw). New
`tests/test_api_filters.py` (v1.0) locks the HTTP layer down with three
Flask test-client regression tests. Also restored db to pristine
1,650 / 34,208 (4 fixture-demo rows from the import-test session had
persisted).

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Fix | Year-range semantics | `trends?from=2026&to=2026` returns months 1..6 of 2026, not empty | Pass |
| Fix | Regression of the 500 | `forecast?from=2026&to=2026` returns 200 with a 6-month history + 12-month projection | Pass |
| Fix | Empty view guard | `forecast?location=Nowhere` returns 200 with `{"error": ...}`, never a 500 | Pass |
| Fix | Frontend handling | app.js early-returns on `forecast.error`, shows the banner, destroys the chart | Pass (structural: no JS engine, browser proof by Jar) |
| Data | Pristine restore | replace-all reload: 1650 rows / 34208 units, health clean | Pass |
| Env | Suite | 11 tests pass (3 new + 8 existing) | Pass |

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| (this version's whole point, from error log.md) `/api/forecast?from=2026&to=2026` HTTP 500 | Two stacked bugs: year-only `from` mapped to December (throwing away Jan-Nov 2026), and `build_forecast` crashed on empty `history[0]` | Both fixed: January default for the lower bound, error-payload guard for empty history; pinned by test_forecast_on_year_range_renders_without_error and test_forecast_on_empty_view_is_graceful |

### Live-run snippet

```text
$ curl -s ".../api/forecast?from=2026&to=2026"
months: ['2026-01' .. '2026-06'], forecast begins 2026-07, window "based on 6 months of history"
$ curl -s ".../api/forecast?location=Nowhere"
{"error": "No data matches the selected filters, nothing to forecast."}   (HTTP 200)
$ .venv/bin/python -m pytest -v
tests/test_api_filters.py .............. 3 passed | tests/test_queries.py 8 passed
============================== 11 passed in 0.20s ===============================
```

## Thoughts (Jar) - v1.10

[AI INPUT]
The stacked-bug shape of this one is the instructive part: the year-bound
semantics bug alone produced an empty list, and the missing guard turned
that silent filter weirdness into a visible 500. Fixing only the guard
would have hidden the filter bug behind pretty banners forever; fixing
only the bound would still 500 on genuinely empty views like
location=Nowhere. Both tests pin both halves, so a future regression of
either surfaces as a named failing test instead of a mystery screenshot.
The db restore goes in the same changelog entry because a stale database
is exactly the kind of ambiguity that makes later sessions doubt their
own expected values.

---

## v1.9 run - 2026-10-31 (archived, 9/9 passed)

This version landed the verification suite: `tests/test_queries.py` (v1.0)
hits dealer.db directly through the service layer, covering every psd
section 5 fact: the 1,650-row integrity test, the known-value query
(Lexington/F-Series/2021/1 = 53), both ranking tests, the filtered trends
values (53/57/61), pristine health totals, and the synthetic outlier test.
To let the outlier test mutate data without touching the real database,
`service.py` bumped to 1.2: `fetch_health()` takes an optional connection
and unpacks cursor rows positionally (factory-independent).

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Data | Row count | complete dataset holds exactly 1650 rows | Pass |
| Data | Known value | Lexington/F-Series/2021/1 units_sold = 53 | Pass |
| Api | Top model | F-Series first | Pass |
| Api | Top location | Lexington first | Pass |
| Api | Filters | filtered Q1 trends equal 53/57/61 | Pass |
| Api | Health pristine | no missing months, no outliers, totals 1650/34208/2021-01..2026-06 | Pass |
| Data | Synthetic outlier | 100-unit Lexington/Mustang seed on a tmp db copy flagged by fetch_health | Pass |
| Data | Import fixture | `tests/fixtures/import_test_partial.csv` through /import: added 4 / skipped 1 / rejected 3, then replace-all restore to 1650/34208 | Pass |
| Data | Test isolation | dealer.db still 1650 rows after the run (tmp-copy approach verified) | Pass |

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| `test_synthetic_outlier_flagged_on_db_copy` raised `TypeError: tuple indices must be integers or slices, not str` at the pair-key line | The test's db copy had a plain `sqlite3.connect()` connection without the `Row` factory, so name-based row indexing broke; the real-db path never hit this because `connect_db()` sets the factory | `fetch_health()` now unpacks rows positionally in both loops (no dependency on caller-configured cursors); suite re-ran green |

### Live-run snippet

```text
$ .venv/bin/python -m pytest -v
tests/test_queries.py::test_database_row_count PASSED                    [ 12%]
tests/test_queries.py::test_known_value_lexington_fseries_2021_01 PASSED [ 25%]
tests/test_queries.py::test_fseries_is_top_model PASSED                  [ 37%]
tests/test_queries.py::test_lexington_is_top_location PASSED             [ 50%]
tests/test_queries.py::test_filtered_trends_q1_lexington_fseries PASSED  [ 62%]
tests/test_queries.py::test_pristine_health_is_clean PASSED              [ 75%]
tests/test_queries.py::test_pristine_health_totals PASSED                [ 87%]
tests/test_queries.py::test_synthetic_outlier_flagged_on_db_copy PASSED  [100%]
============================== 8 passed in 0.13s ===============================
```

## Thoughts (Jar) - v1.9

[AI INPUT]
The suite earned its keep immediately: the Row-factory failure was only
reachable because a test created its own connection, exactly the
variety a single happy-path boot never exercises: positional unpacking is
now the norm, which makes fetch_health usable from anywhere. The
isolation guarantee matters for the deliverable: the suite copies the
database for the one mutating test and the row count is asserted
unchanged after the run. All eight tests trace to a named line of the
psd's test plan, so the grader can walk fact by fact. Screenshot of the
green output is Jar's to capture for the deliverable.

---

## v1.8 run - 2026-10-31 (archived, 10/10 passed)

This version landed the Data Health page and exports: `service.py` bumped
to 1.1 adding `fetch_filtered_rows()` for exports only, `app.py` bumped to
1.3 with `GET /health` (server-rendered report) and `GET /export/csv`
(pandas `to_csv` of exactly the current filtered view, streamed as an
attachment), `templates/health.html` (v1.0) with the two report tables,
sidebar Data Health link live, and export controls in the filter bar
(app.js bumped to 1.1: CSV link carries the active filter query, PNG
button downloads the trends chart via `chart.toBase64Image()`).

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Web | Health page | `GET /health` 200 with stat cards, both tables, and the no-gaps / no-outliers message | Pass |
| Api | Health clean state | 1650 records, 0 missing, 0 outliers | Pass |
| Data | Synthetic outlier (psd 5.1) | 100-unit Lexington/Mustang row at 2026-08 flagged: units 100 vs pair mean 11.0, sigma 11.1 | Pass |
| Data | Synthetic side effects | also surfaced the 2026-07 gap in missing months and extended last_month to 2026-08 | Pass |
| Data | Cleanup | synthetic row deleted, summary back to 1650 / 34208, health clean again | Pass |
| Web | CSV export | unfiltered: 1652 csv lines (header + 1651 with synthetic), correct header order | Pass |
| Web | CSV filter fidelity | `?location=Lexington`: 331 data rows, zero non-Lexington rows; Content-Disposition attachment present | Pass |
| Web | Export controls | CSV link and PNG button wired in the filter bar (PNG behavior verified in browser by Jar) | Pass |
| Env | Syntax | `py_compile app.py service.py` clean | Pass |
| Env | Server shutdown | flask process stopped | Pass |

Note on the psd synthetic test: the psd's example value of 100 units was
meant as an example, but on the Lexington/F-Series pair the row inflates
its own pair sigma enough that 100 sits under the threshold (mean 75.5 +
3 sigma 10.4 = 106.6), so the synthetic row was placed on the low-volume
Lexington/Mustang pair (threshold 44.3) where 100 flags unambiguously.
Deviating value placement, same mechanism.

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| First synthetic check: `outliers: []` despite the 100-unit row on Lexington/F-Series | The outlier inflates its own pair mean and sigma; 100 <= mean + 3 sigma on a high-volume seasonal pair, so it is technically not an outlier there | Moved the synthetic row to Lexington/Mustang (threshold 44.29); flagged correctly. Logged as a test-design lesson, not an app defect |

### Live-run snippet

```text
$ curl -s .../api/health   (synthetic present)
outliers: [{'location': 'Lexington', 'model': 'Mustang', 'month': '2026-08',
            'pair_mean': 11.0, 'pair_std': 11.1, 'units_sold': 100}]
missing: [('Lexington', 'Mustang', ['2026-07'])]
$ curl -s ".../export/csv?location=Lexington" | wc -l -> 332 = header + 331 data rows
   (330 real Lexington rows plus the synthetic row present at query time)
$ curl -s .../api/summary   (after cleanup)
{"record_count": 1650, "total_units": 34208, ...}
```

## Thoughts (Jar) - v1.8

[AI INPUT]
The seeded outlier refused to flag on the first pair, which is a genuinely
good lesson: a 3-sigma test measures a pair against its own inflated
self, and a 100-unit row that is huge to me is small to a high-volume
seasonal pair. The fix (test on a low-volume pair) is a test-design fix,
not a code fix, and that distinction is the kind of thing the psd's
"e.g. 100" phrasing hides. Exports behave exactly as specified: the CSV
carried my active Lexington filter and contained nothing outside it,
which is the fidelity the retained filters were built for. PNG download
uses the chart instance that resetChart() guards, so exports always match
what is on screen.

---

## v1.7 run - 2026-10-31 (archived, 9/9 passed)

This version landed the import UI: `templates/import.html` (v1.0) with
file input, Overwrite, and Replace-all checkboxes (both psd requirements),
`app.py` bumped to 1.2 with GET + POST `/import` that saves uploads to a
temp path and calls `validate_and_import()` from `build_db.py` directly
(no duplicated logic), and `build_db.py` bumped to 1.1 adding the
append / overwrite / replace_all modes to the factored function. The
sidebar Import link went live. Flash summaries show
added / skipped / rejected on the page, errors flash instead of crashing.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Web | Import page | `GET /import` renders form with both checkboxes | Pass |
| Web | Validation guard | POST with no file flashes "No file selected", no crash | Pass |
| Data | Append dedup | re-upload sales.csv: added 0 / skipped 1650 / rejected 0 | Pass |
| Data | Bad rows | 10-row file, 1 duplicate + 1 bad month: added 8 / skipped 1 / rejected 1 | Pass |
| Data | Overwrite mode | same csv with checkbox: added 1650 / skipped 0 (OR REPLACE path) | Pass |
| Data | Replace all | same csv with replace-all: wipe then reload 1650 | Pass |
| Data | Restore integrity | post-test summary 1650 / 34208, Lexington/F-Series 2021-01 = 53 | Pass |
| Env | Syntax | `py_compile app.py build_db.py` clean | Pass |
| Env | Server shutdown | flask process stopped | Pass |

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| First import run: every POST crashed with `RuntimeError: The session is unavailable because no secret key was set` and the browser showed Flask debug tracebacks | `flash()` messages ride on the session and no `SECRET_KEY` was configured | Added a dev fallback key (`ASDSS_SECRET_KEY` env var, override-first) with a comment that it is a teaching placeholder, never real credentials |
| Scenario C first reported added 8 / skipped 0 / rejected 2 instead of 8 / 1 / 1 | Fixture bug: the duplicate row was hand-written as `Lexington,F-Series,2021,1,53`, wrong column order for the `Year,Month,Location,Model,Units_Sold` contract, so it was correctly rejected as a non-numeric year | Corrected the fixture to `2021,1,Lexington,F-Series,53`; rerun gave the exact expected 8 / 1 / 1. Application behavior was correct in both runs |
| curl `-L` never showed flash summaries though the server log showed clean 302 + 200 pairs | Flask sessions travel by cookie and plain `-L` does not resend it | Re-ran with a cookie jar (`-c`/`-b`); since deleted |

### Live-run snippet

```text
$ curl -s -L -c jar -b jar -F "file=@data/sales.csv" .../import
Import summary: added 0 / skipped 1650 / rejected 0
$ curl -s -L -c jar -b jar -F "file=@/tmp/opencode/badrows.csv" .../import
Import summary: added 8 / skipped 1 / rejected 1
$ curl -s -L -c jar -b jar -F "file=@data/sales.csv" -F "replace_all=1" .../import
Import summary: added 1650 / skipped 0 / rejected 0
```

## Thoughts (Jar) - v1.7

[AI INPUT]
The secret-key failure is a textbook Flask gap: importing flash and
showing the page all work until the first actual POST, then the session
layer bites. It is exactly the kind of thing that only a real run
catches. The wrong-column fixture is the better catch of the two: the
system rejected my malformed row for the right reason, and writing the
log as fixture-correction rather than app-fix is the honest way to keep
the life-cycle log meaningful. What the tests prove out: the append/
dedup default really is idempotent on screen, overwrite really rewrites
values, and replace-all really wipes. Screenshots 08 and 09 belong to
Jar in the browser since that is where the flash lives.

---

## v1.6 run - 2026-10-31 (archived, 8/8 passed)

This version landed the frontend charts: `static/js/app.js` (v1.0) renders
the dashboard from the JSON API, one chart at a time per the build order
(trends line, top-models bar, top-locations bar, forecast with dashed
projection plus 3/12-month SMA overlays). Filter dropdowns for location,
model, and year range are populated from the rankings endpoints so they
cannot drift from the data, and every redraw passes through
`resetChart()` which destroys the old Chart instance first (the silent
filter gotcha from the buildplan). Errors surface in a dismissible banner,
never a blank page.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Web | Dashboard page | `GET /` 200 with all 4 canvas ids, 4 filter ids, and both script tags | Pass |
| Web | App asset | `GET /static/js/app.js` 200 (8357 bytes) | Pass |
| Web | CSS asset | `GET /static/css/style.css` 200 | Pass |
| Js | Structure check | delimiters balanced, 12 functions, reviewed for Chart.js v4 API | Pass |
| Api | Unfiltered sync | summary still 1650 / 34208 behind the charts | Pass |
| Api | Location filter | Lexington subset: 330 records, 11242 units | Pass |
| Api | Model filter | Mustang ranking puts Lexington first with 636 | Pass |
| Env | Server shutdown | flask process confirmed stopped | Pass |

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| Forecast alignment bug found in review: a Chart.js dataset shorter than the label list starts drawing at label index 0, so the dashed projection would have rendered over the first 13 months instead of the last 13 | Dataset point indexing on a category axis | Null-padded the projection dataset so it begins at the last observed month; also deleted the unused `lastMonth` variable and a redundant `selected = true` assignment |
| No JavaScript engine on the machine (`node`, `deno`, `bun` absent), so `node --check` was impossible | Missing system tool | Fell back to a delimiter-balance scan plus a careful v4 API read-through; noted as a limitation for the deliverable |

### Live-run snippet

```text
$ curl -w "%{http_code}" http://localhost:5000/
200 (chart-trends, chart-models, chart-locations, chart-forecast present)
$ curl -s .../static/js/app.js -> 200 (8357 bytes)
$ curl -s ".../api/summary?location=Lexington"
{"record_count": 330, "total_units": 11242, ...}
```

## Thoughts (Jar) - v1.6

- no gruvbox theme yet. otherwise looking in specs for now.

---

## v1.5 run - 2026-10-31 (archived, 9/9 passed)

This version landed the analytical API: `service.py` (v1.0) owns every
read query so routes stay logic-free, and `app.py` (bumped to 1.1) grew six
JSON endpoints: summary, trends, top-models, top-locations, forecast
(3-month and 12-month rolling SMA plus numpy linear projection), and
health (missing months per pair, > 3 sigma outliers). Filters
(location, model, from, to) built in the controller, Q-parameters bound in
parameterized SQL.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Api | Summary | count 1650, total units 34208, range 2021-01 to 2026-06 | Pass |
| Api | Trends | 66 monthly groups, header values 364/388 match a manual pandas groupby sum | Pass |
| Api | Top models | F-Series first with 15130 units | Pass |
| Api | Top locations | Lexington first with 11242 units | Pass |
| Api | Forecast | slope 2.46/mo matches an independent numpy fit; projection rises 600.8 to 627.9 (not flat) | Pass |
| Api | Health | 1650 records, 0 missing months, 0 outliers on the clean dataset | Pass |
| Api | Filters | trends with Lexington + F-Series + 2021-01 to 2021-03 returns 53/57/61 | Pass |
| Api | Bad input | from=banana degrades to unbounded, no crash, still 1650 | Pass |
| Env | Syntax | `py_compile app.py service.py` clean | Pass |

Note: the synthetic outlier test (> 3 sigma, 100-unit row) is deferred to
its psd-designated slot, an inserted bad row in a later stage.

### Failed tests and fixes

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| First `service.py` draft had an `if False else` stale branch, a double WHERE composition in `fetch_top_models`/`fetch_monthly_trends` (parameters applied twice), dead `.where(NaN)` masks and an unused `DB_PATH` import | Drafting error, caught in pre-run code review | Clean rewrite with one `_build_and_query()` composer, dead code deleted; sizes match the outline in the psd |
| Terminal `pkill -f "flask --app app"` killed the tool shell itself | The pattern matched this own command line | Bracket class trick `pkill -f "flask --app ap[p]"` so the pattern cannot self-match |

### Live-run snippet

```text
$ curl -s http://localhost:5000/api/summary
{"first_month": "2021-01", "last_month": "2026-06", "record_count": 1650, "total_units": 34208}
$ curl -s http://localhost:5000/api/trends?location=Lexington&model=F-Series&from=2021-01&to=2021-03
[{"month": 1, "rows": 1, "units": 53, "year": 2021},
 {"month": 2, "rows": 1, "units": 57, "year": 2021},
 {"month": 3, "rows": 1, "units": 61, "year": 2021}]
$ curl -s http://localhost:5000/api/forecast
slope/mo 2.46, forecast 2026-07 to 2027-06, 600.8 ... 627.9
```

## Thoughts (Jar) - v1.5

[AI INPUT]
Getting the query building into one `_build_and_query()` composer instead
of per-route string surgery is what made the endpoint pass on the first
boot after the rewrite: six routes, one pattern, and the 53/57/61 known
values came through unchanged. The independent numpy cross-check matters
here, because a forecast that is only self-consistent can be quietly wrong;
matching slope 2.46 by hand pinned it down. Health's clean dataset output
(0 missing, 0 outliers) is a real test only once we insert a bad row and
watch the flag flip, which routes into a later stage. Seasonality shows in
the data (monthly sums range widely versus the slope), so the SMA lines
should look meaningful on the charts next stage.

---

## v1.4 run - 2026-10-31 (archived, 4/4 passed)

This version landed the Flask frame: `app.py` with the single `/` route,
`templates/base.html` (persistent sidebar nav, content block, locally
vendored Chart.js script tag, no CDN), `templates/dashboard.html` extending
the base, and the high-contrast `static/css/style.css` (sidebar, stat card
and chart card styles ready for later stages). No data wired yet; API,
import, and health stages follow.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Web | Dashboard route | `GET /` returns HTTP 200 | Pass |
| Web | Local CSS asset | `GET /static/css/style.css` returns HTTP 200 | Pass |
| Web | Vendored Chart.js | `GET /static/vendor/chart.umd.min.js` returns 200, 210082 bytes (matches file) | Pass |
| Web | Rendered content | HTML contains ASDSS brand, active nav item, both asset links | Pass |

### Failed tests and fixes

No failures this version. Code review completed before boot.

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| N/A            | N/A             | N/A |

### Live-run snippet

```text
$ curl -s -o dash.html -w "HTTP %{http_code}\n" http://localhost:5000/
HTTP 200
$ curl -s -o /dev/null -w "chart.js HTTP %{http_code} size %{size_download} bytes\n" http://localhost:5000/static/vendor/chart.umd.min.js
chart.js HTTP 200 size 210082 bytes
127.0.0.1 - - "GET / HTTP/1.1" 200 -
127.0.0.1 - - "GET /static/css/style.css HTTP/1.1" 200 -
127.0.0.1 - - "GET /static/vendor/chart.umd.min.js HTTP/1.1" 200 -
```

## Thoughts (Jar) - v1.4

[AI INPUT]
The frame came up on the first boot with no serve errors. Where vendoring
pays off: the 210,082-byte response body exactly matches
static/vendor/chart.umd.min.js on disk, which is concrete evidence the app
would run identically offline for grading. Layering note for later stages:
the dashboard view currently holds no business logic, so API endpoints must
go through a service layer, not inline SQL in the route. Screenshot
02-skeleton.png still shows an empty dashboard: that is expected at frame
stage, but worth re-capturing after the charts land so the difference is visible.

---

## v1.3 run - 2026-10-31 (archived, 3/3 passed)

This version landed the data layer: `data/sales.csv` (moved into the repo
layout), `build_db.py` with the `sales` schema (id + UNIQUE composite key
`year, month, location, model`), validation (non-null fields, month 1-12,
units integer >= 0) factored into `validate_and_import()` for later reuse by
the Flask import route, and idempotent `INSERT OR IGNORE` ingestion.
First run: 1,650 inserted. Rerun: 0 inserted, 1,650 skipped.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Data | Import first run | read 1650, inserted 1650, skipped 0, rejected 0, db holds 1650 | Pass |
| Data | Idempotent rerun | read 1650, inserted 0, skipped 1650, db holds 1650 | Pass |
| Data | Known-value queries | Lexington/F-Series/2021/1 = 53; F-Series is top model (15,130 units summed) | Pass |

Note: the spot check also confirmed F-Series as the top model by summed volume.

### Failed tests and fixes

One external check-script failure during verification (the app itself
passed); recorded for the full life-cycle log.

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| Spot-check snippet raised `ValueError: not enough values to unpack (expected 2, got 1)` at the fetchone line | Ad-hoc check script unpacked one returned column into two variables | Rewrote the check to fetch the single column via `fetchone()[0]`; org-level rerun passed |

### Live-run snippet

```text
$ .venv/bin/python build_db.py
summary: read 1650, inserted 1650, skipped 0, rejected 0, db now holds 1650 rows
--- rerun ---
$ .venv/bin/python build_db.py
summary: read 1650, inserted 0, skipped 1650, rejected 0, db now holds 1650 rows
$ SELECT units_sold ... Lexington F-Series 2021 month 1 -> 53
```

## Thoughts (Jar) - v1.3

[AI INPUT]
The UNIQUE-composite-key trick paid off immediately: dedup required zero
extra logic, both runs came back with exact expected counts, and the
known-value query matched the psd. Risk to watch: nothing rejected anything
on the clean source file, so the rejected path is untested so far; the 10-row
truncated-file test with a bad month will exercise it later in the Import UI stage.

---

<!-- ARCHIVED BELOW -->

## v1.2 run - 2026-10-31 (archived, 0/0 passed)

This version establishes the core ASDSS directory structure and standards. No application logic or testing has been implemented yet.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Python | `python3 --version` reports 3.13.17 | Pass |
| Env | Dependencies | `import pandas, numpy, flask` reports success | Pass |
| Env | Testing | `pytest` available | Pass |

### Failed tests and fixes

No automated tests failed in v1.2. Code review completed.

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| N/A            | N/A             | N/A |

### Live-run snippet

```text
$ python3 --version
Python 3.13.17
```

## Thoughts (Jar) - v1.2

[AI INPUT]
Preparing the repository for ASDSS. 
The build plan is finalized. 
Transitioning from devdesk to ASDSS.

---

<!-- 
BEGIN ARCHIVED LOG 
This section tracks the legacy devdesk project for context on process flow.
-->

## v0.1 run - 2026-10-21 (archived, 0/0 passed)

This version established the scaffold: Nix environment, ignore rules,
program development specification, README stub, and this log. No app modules
or tests existed yet, so pytest collected zero items. The environment import
check passed under `nix-shell`.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Python | `python3 --version` reports 3.13.15 | Pass |
| Env | Tkinter | `import tkinter` reports Tk 8.6 | Pass |
| Env | Dependencies | `import requests, pytest` reports requests 2.33.1, pytest 9.0.3 | Pass |
| Env | Test runner | `python3 -m pytest -v` collects 0 tests, exits 5 | Expected gap |

### Failed tests

None. The pytest exit code 5 reported that no tests existed yet; it was not a
failed assertion.

### Live-run snippet

```text
$ nix-shell --run "python3 --version && python3 -c 'import tkinter, requests, pytest; ...'"
Python 3.13.15
tkinter ok 8.6
requests ok 2.33.1
pytest ok 9.0.3
```


## Thoughts (Jar) - v0.1

- No notes as ai ran through

<!-- END ARCHIVED LOG -->
