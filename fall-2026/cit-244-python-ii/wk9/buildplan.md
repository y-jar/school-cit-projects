## build plan

# version: 1.1

#### PRE-STEP: Environment Preparation (SUPERSEDED 2026-10-31)
This block is superseded. The repo already IS the project root, and the
layout stays flat per STANDARDS.md section 1: `.py` sources, `results.md`,
`.gitignore`, and `README.md` at the root, with `docjar/` and `data/` as
subdirectories. Do not create an `asdss/` subdirectory or move the docs.
The data file moves from `Ford_Revised_Dealership_Workbook.csv` to
`data/sales.csv` during the Data layer stage below, not in a pre-step.
Original block, kept for reference only:

> 1. `mkdir -p asdss/data asdss/templates asdss/static/js asdss/static/css asdss/static/vendor asdss/tests asdss/docjar/notebin/wk9/imgbin asdss/docjar/notebin/wk9/prompts.md`
> 2. `mv *.md asdss/` (except for the buildplan itself)
> 3. `mv Ford_Revised_Dealership_Workbook.csv asdss/data/sales.csv`
> 4. `mv Ford_Revised_Dealership_Workbook.xlsx asdss/data/`
> 5. `cd asdss`

#### Setup
1. build: set up git, setup python venv and source it.
2. pip install flask pandas numpy
3. freeze reqs
file layout:
```bash
asdss/
  app.py
  build_db.py
  data/sales.csv      # the CSV file
  dealer.db            # generated, add to .gitignore
  templates/           # (base.html, dashboard.html, import.html, health.html)
  static/              # (js/app.js, css/style.css, vendor/chart.umd.min.js)
  tests/test_queries.py # validation tests
  docjar/notebin/wk9/imgbin/  # screenshots
  docjar/notebin/wk9/prompts.md  # chronological prompt log
```
4. vendor chart.js locally (`static/vendor/chart.umd.min.js`) — no CDN. portable = offline = matches the psd.
5. `.gitignore` gets `dealer.db`, `.venv/`, `__pycache__/`, `docjar/notebin/wk9/imgbin/*.tmp`
6. first commit right after the skeleton loads, **only upon user approval**.

#### Data layer (backend + db setup)
1. `build_db.py` runs standalone (not through flask) so i can test it without a server.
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
6. **CRITICAL ARCHITECTURAL CONSTRAINT:** Factor the `validate_and_import(path, conn)` function into `build_db.py`. The Flask `import` route in `app.py` **MUST** import and use this *exact* same function. Do NOT duplicate validation logic in `app.py`.
7. **done when:** first run prints **1,650 inserted**. rerun prints **0 inserted, 1,650 skipped**. `SELECT units_sold ... WHERE location='Lexington' AND model='F-Series' AND year=2021 AND month=1` returns **53**.
8. commit + screenshot terminal → `docjar/notebin/wk9/imgbin/01-import.png`.

#### Flask Frame
1. `app.py` with **one** route `/` rendering `dashboard.html`, which `{% extends "base.html" %}`.
2. `base.html` = sidebar nav (Dashboard, Import, Data Health) + content block + the local chart.js `<script>`. no data on the page yet.
3. **STRICT REQUIREMENT:** No external CDNs for JS or CSS. All assets (including Chart.js) **MUST** be local in the `static/` directory to ensure portability.
4. run `flask --app app run --debug`, open `localhost:5000`.
5. **done when:** empty-but-styled dashboard renders with the sidebar visible.
6. commit + `docjar/notebin/wk9/imgbin/02-skeleton.png`.

#### API endpoints
1. do them **one at a time**, in this order. each returns json and accepts `location`, `model`, `from`, `to` query params:
   | endpoint | query | expected |
   |---|---|---|
   | `/api/summary` | total units, record count, date range | count = **1650** |
   | `/api/trends` | `GROUP BY year, month` monthly aggregates | matches manual sum |
   | `/api/top-models` | `GROUP BY model ORDER BY SUM(units_sold) DESC` | **F-Series** first |
   | `/api/top-locations` | `GROUP BY location ...` | **Lexington** first |
   | `/api/forecast` | monthly agg → pandas 12-mo SMA → `numpy.polyfit(x,y,1)` | line continues the trend, not flat |
   | `/api/health` | missing months per loc/model, outliers >3σ from model mean | **Synthetic row (e.g. 100 units) flagged** |
2. test each with `curl -s localhost:5000/api/trends | python -m json.tool` **before** touching the frontend. save the json into `docjar/notebin/wk9/prompts.md` — it's evidence.
3. **done when:** all six return sane json and the saved outputs match the "expected" column.
4. commit after each endpoint.

#### Frontend charts
1. one chart at a time, in this order: trends line → top-models bar → top-locations bar → forecast (same line chart + a dashed second dataset) → then wire the filters.
2. filter dropdowns (location, model, year-range) trigger a re-fetch + redraw of the *active* charts.
3. **gotcha:** destroy the old chart before redrawing — `if (chart) chart.destroy()` — otherwise filters silently do nothing.
4. **done when:** each chart individually screenshotted, plus one screenshot with `Location = Lexington` applied showing all charts visibly changed.
5. commit + `docjar/notebin/wk9/imgbin/03-trends.png` … `06-forecast.png` + `07-filtered.png`.

#### Import UI
1. `import.html` form → POST `/import` → save upload to a temp path → call `validate_and_import()` from `build_db.py`.
2. flash a summary: "added X / skipped Y / rejected Z".
3. **tests (screenshot both):**
   - upload the *same* file again → expect **0 added, 1,650 skipped**.
   - upload a hand-truncated 10-row file with 1 duplicate + 1 bad month → expect the added/skipped/rejected split.
4. **done when:** the "append + dedup" behavior is proven on screen.
5. commit + `docjar/notebin/wk9/imgbin/08-import-dedup.png`, `09-import-badrows.png`.

#### Data health + my export
1. health panel: record count, date range, missing-months table, outlier list.
2. export CSV: `df.to_csv()` of the **current filtered view**.
3. export PNG: `chart.toBase64Image()` → download anchor.
4. **done when:** health panel shows a **Synthetic Outlier** row, and a filtered CSV download only contains the filtered rows.
5. commit + `docjar/notebin/wk9/imgbin/10-health.png`, `11-export.png`.

#### Test run and packaging
1. `tests/test_queries.py` hits the db **directly** and asserts: 1650 rows, Lexington/F-Series/2021/1 = 53, F-Series top, Lexington top, **Synthetic outlier flagged**.
2. run `pytest -v`, screenshot the green output.
3. assemble the pdf using the prompt log in `docjar/notebin/wk9/prompts.md`.
4. push repo, export pdf, done.

#### notes on running this with the local model
- paste file contents *explicitly* per prompt.
- **one file per prompt.**
- *you* run the commands, not the model. paste the *output* back.
- read every generated line before running it.
- keep `docjar/notebin/wk9/prompts.md` updated as you go.
