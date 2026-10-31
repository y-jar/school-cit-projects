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

<!-- version: 1.4 -->

Version: v1.4 | Latest run: 2026-10-31 | Runner: `.venv/bin/flask --app app run --debug` | 4/4 passed

## v1.4 run - 2026-10-31 (latest, 4/4 passed)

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
