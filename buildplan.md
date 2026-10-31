## build plan
<!--I want to try out again python env, ive been using nix too much haha though it is cleaner..-->

#### Setup
1. build: set up git, setup python venv and source it.
2. pip install flask pandas numpy
3. freeze reqs
file layout:
```bash
ford-dealer-app/
  app.py
  build_db.py
  data/sales.csv      # the csvS will be here
  dealer.db      # generated, add to .gitignore
  templates/  (base.html, dashboard.html, import.html, health.html) # learned from webpage dev, we love templation
  static/  (js/app.js, css/style.css, vendor/chart.umd.min.js)
  tests/test_queries.py # ai  will mostly interact with this, i will be reading it.
  screenshots/ # will be used for the pain output pdf
  session-log/  # every prompt + model reply, one file per exchange
```
4. vendor chart.js locally (`static/vendor/chart.umd.min.js`) — no CDN. portable = offline = matches the psd. //small but it's a line in the reflection about spec-to-implementation
5. `.gitignore` gets `dealer.db`, `.venv/`, `__pycache__/`, `screenshots/*.tmp`
6. first commit right after the skeleton loads, even if empty.

#### Data layer (backend + db setup)
1. `build_db.py` runs standalone (not through flask) so i can test it without a server. //if the db is broken everything after is wasted work
2. schema:
   ```sql
   CREATE TABLE sales (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
     year INTEGER NOT NULL,
     month INTEGER NOT NULL CHECK(month BETWEEN 1 AND 12),
     location TEXT NOT NULL,
     model TEXT NOT NULL,
     units_sold INTEGER NOT NULL CHECK(units_sold >= 0),
     UNIQUE(year, month, location, model)
   );
   ```
   the `UNIQUE` is the whole trick — dedup becomes free.
3. read `data/sales.csv` with pandas, validate: non-null fields, month 1–12, units numeric ≥ 0.
4. insert with `INSERT OR IGNORE` so reruns are idempotent.
5. print summary: rows read / inserted / skipped / rejected.
6. factor the validate+import into a shared function `validate_and_import(path, conn)` in `build_db.py` — the flask import route will call the *same* function later. //one source of truth, no drift between "build" and "import"
7. **done when:** first run prints **1,650 inserted**. rerun prints **0 inserted, 1,650 skipped**. `SELECT units_sold ... WHERE location='Lexington' AND model='F-Series' AND year=2021 AND month=1` returns **53**.
8. commit + screenshot terminal → `screenshots/01-import.png`.

#### Flask Frame
1. `app.py` with **one** route `/` rendering `dashboard.html`, which `{% extends "base.html" %}`.
2. `base.html` = sidebar nav (Dashboard, Import, Data Health) + content block + the local chart.js `<script>` tag. no data on the page yet.
3. run `flask --app app run --debug`, open `localhost:5000`.
4. **done when:** empty-but-styled dashboard renders with the sidebar visible. //this is the "app runs" baseline screenshot — the one the professor will see first
5. commit + `screenshots/02-skeleton.png`.

#### API endpoints.. will be hard//
//not actually hard — it's 6 nearly-identical SQL queries behind `GROUP BY`. build one, copy the pattern.
1. do them **one at a time**, in this order. each returns json and accepts `location`, `model`, `from`, `to` query params:
   | endpoint | query | expected |
   |---|---|---|
   | `/api/summary` | total units, record count, date range | count = **1650** |
   | `/api/trends` | `GROUP BY year, month` monthly aggregates | matches manual sum |
   | `/api/top-models` | `GROUP BY model ORDER BY SUM(units_sold) DESC` | **F-Series** first |
   | `/api/top-locations` | `GROUP BY location ...` | **Lexington** first |
   | `/api/forecast` | monthly agg → pandas 12-mo SMA → `numpy.polyfit(x,y,1)` | line continues the trend, not flat |
   | `/api/health` | missing months per loc/model, outliers >3σ from model mean | **Maysville/Mustang/Sep-2021 = 1** flagged |
2. test each with `curl -s localhost:5000/api/trends | python -m json.tool` **before** touching the frontend. save the json into `session-log/` — it's evidence.
3. **done when:** all six return sane json and the saved outputs match the "expected" column. //the expected values are the test, not a suggestion
4. commit after each endpoint. //history is the process evidence

#### Frontend charts
1. one chart at a time, in this order: trends line → top-models bar → top-locations bar → forecast (same line chart + a dashed second dataset) → then wire the filters.
2. filter dropdowns (location, model, year-range) trigger a re-fetch + redraw of the *active* charts.
3. **gotcha:** destroy the old chart before redrawing — `if (chart) chart.destroy()` — otherwise filters silently do nothing. //will hit this, note it in the reflection
4. **done when:** each chart individually screenshotted, plus one screenshot with `Location = Lexington` applied showing all charts visibly changed.
5. commit + screenshots `03-trends.png` … `06-forecast.png` + `07-filtered.png`.

#### Import UI
1. `import.html` form → POST `/import` → save upload to a temp path → call `validate_and_import()` from `build_db.py` (the shared function from Data layer step 6).
2. flash a summary: "added X / skipped Y / rejected Z".
3. **tests (screenshot both):**
   - upload the *same* file again → expect **0 added, 1,650 skipped**.
   - upload a hand-truncated 10-row file with 1 duplicate + 1 bad month → expect the added/skipped/rejected split. //the second test is the interesting one
4. **done when:** the "append + dedup" behavior is proven on screen, not just asserted in the psd.
5. commit + `screenshots/08-import-dedup.png`, `09-import-badrows.png`.

#### Data health + my export
1. health panel: record count, date range, missing-months table (which loc/model/year-month combos have no row), outlier list. //the boss's "is this data broken?" screen
2. export CSV: `df.to_csv()` of the **current filtered view** (not the whole table — must respect the filters).
3. export PNG: `chart.toBase64Image()` → download anchor. //professor said "evidence", boss said "something useful" — this is literally both
4. **done when:** health panel shows the Maysville outlier row, and a filtered CSV download only contains the filtered rows.
5. commit + `screenshots/10-health.png`, `11-export.png`.

#### Test run and packaging
1. `tests/test_queries.py` hits the db **directly** (no flask) and asserts the locked-in values: 1650 rows, Lexington/F-Series/2021/1 = 53, F-Series top model, Lexington top location, Maysville/Mustang/2021/9 = 1 outlier. //this file is the "testing" the professor asked for
2. run `pytest -v`, screenshot the green output.
3. assemble the pdf:
   - every prompt + model reply, in order, from `session-log/` (one file per exchange — kept as we go, not reconstructed at the end)
   - all screenshots in order, each captioned with **what it proves**
   - the pytest output
   - a one-paragraph reflection: why decision-support over a flashy map, the flying-car-gyro idea as a discarded option, the chart-destroy gotcha, what i'd add with more time (real regression, a map view)
4. push repo, export pdf, done.
5. **done when:** pdf opens, every screenshot has a caption, and the reflection answers "what did i get out of this" in a sentence a tired professor will read.

---

#### notes on running this with the local model
//tacking this on because it's the thing that'll actually eat hours
- paste file contents *explicitly* per prompt — local models can't fetch your files.
- **one file per prompt.** "write `build_db.py`" → paste back → "now `app.py` importing `validate_and_import` from build_db". "build the whole app" fails.
- *you* run the commands, not the model. paste the *output* back. //doubles as session evidence
- read every generated line before running it — local models make quiet column-name and off-by-one mistakes; the phase-1 and phase-3 tests catch most cheaply.
- keep `session-log/` at two minutes per exchange. reconstructing at the end is miserable.

**time budget:** setup+db+skeleton ~2h · api ~2–3h · charts+filters ~2–3h · import+health+export ~2h · tests+pdf ~1–2h → **~10–12h**. front-load setup+db: if the thin slice (csv → db → one query → one chart) works by hour 2, the rest is repetition.
