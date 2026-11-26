# README - AssetVault

CIT 244 Python II, week 13. A unified IT asset inventory system that
consolidates computer, printer, and server spreadsheets into one portable
JSON file, plus a management GUI and a search and sort benchmark app.

<!-- version: 0.10 -->

## Status

Complete. All eight modules are done and the full suite passes 164 tests.
v0.9 added boss-facing charts and a clean PDF; v0.10 regenerated the
benchmark tier at 5000 entries per type (15000 records) so the sort and
search tests run against files that meet the 5000-entry requirement. The
deliverable write-up is at
`docs/deliverables/park.jones.assetvaultwk13.md` with its PDF generated
by pandoc + xelatex, and test files live under `docs/deliverables/testfiles/`.

## What the assignment asks for

| Part | Deliverable | Module |
|------|-------------|--------|
| 1 | Schema analysis and design | `docs/devnotes/park.jones.assetvault.psd.md` |
| 2 | CSV to JSON conversion utility | `convert_app.py` plus `asset_core.py`, `inventory_store.py` |
| 3 | Inventory management GUI | `gui_app.py`, `park.jones.assetvault.py` |
| 4 | Search and sort benchmark | `benchmark_app.py` |

## Run

```bash
nix-shell
python3 park.jones.assetvault.py
python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
python3 generate_test_data.py --preset all --seed 244
python3 convert_app.py data/generated/benchmark/*.csv --out data/generated/benchmark/inventory.json
python3 benchmark_app.py data/generated/benchmark/inventory.json
python3 export_inventory.py data/inventory.json --format csv --out inventory.csv
python3 export_inventory.py data/inventory.json --format sql --out inventory.sql
python3 make_charts.py
python3 -m pytest -v
```

`shell.nix` supplies Python with `tkinter`, `pytest`, and `matplotlib`.

## PDF

The deliverable PDF is generated with the host's pandoc and xelatex:

```bash
cd docs/deliverables
pandoc park.jones.assetvaultwk13.md -o park.jones.assetvaultwk13.pdf \
  --pdf-engine=xelatex -H pdf_style.tex --toc --toc-depth=2
```

## Data safety

- `provided.info/` is read-only. The converter never writes there.
- The inventory is a JSON file. No database is used.
- Generated test data lives under `data/generated/` and is not source.
- The GUI warns before deleting a record and before closing with unsaved
  changes.

## Module map

| Module | Responsibility |
|--------|----------------|
| `asset_core.py` | schema, normalization, validation, provenance, collisions |
| `inventory_store.py` | JSON load and save, dict plus order list |
| `convert_app.py` | multi-file CSV to JSON conversion and quarantine report |
| `gui_app.py` | Tkinter inventory manager, no schema rules |
| `benchmark_app.py` | search and sort benchmark harness and reports |
| `generate_test_data.py` | deterministic synthetic CSV generator |
| `export_inventory.py` | CSV and SQL export of the inventory |
| `make_charts.py` | boss-facing dashboard and benchmark charts |
| `park.jones.assetvault.py` | thin GUI entry point, name in filename |
| `tests/` | pytest suite and fixtures |
| `docs/devnotes/park.jones.assetvault.psd.md` | product contract |
| `ai.log/stgN.md` | word-for-word prompt logs per stage |
| `docs/deliverables/` | final write-up, PDF, and test files |

## Per-version features

- v0.10: benchmark tier regenerated at 5000 entries per type (15000 records).
- v0.9: boss charts, tidy write-up, and a clean pandoc + xelatex PDF.
- v0.8: GUI fixes, dark theme, auto-category detection, CSV and SQL export.
- v0.7: fixtures. Frozen `tests/fixtures/` plus `tests/test_fixtures.py`.
- v0.6: benchmark. `benchmark_app.py` plus `tests/test_benchmark_app.py`.
- v0.5: GUI. `gui_app.py` and `park.jones.assetvault.py` plus `details_summary` tests.
- v0.4: converter. `inventory_store.py` and `convert_app.py` plus tests.
- v0.3: generator. `generate_test_data.py` plus `tests/test_generate_test_data.py`.
- v0.2: shared core. `asset_core.py` plus `tests/test_asset_core.py`.
- v0.1: scaffold. Authority docs, psd, build plan, prompt-log standard,
  environment, and README.
