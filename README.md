# README - AssetVault

CIT 244 Python II, week 13. A unified IT asset inventory system that
consolidates computer, printer, and server spreadsheets into one portable
JSON file, plus a management GUI and a search and sort benchmark app.

<!-- version: 0.7 -->

## Status

Complete. All six modules are done and the full suite passes 153 tests. The
deliverable write-up is at
`docs/deliverables/park.jones.assetvaultwk13.md` with its PDF exported from
CherryTree, and test files live under `docs/deliverables/testfiles/`.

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
python3 -m pytest -v
```

`shell.nix` supplies Python with `tkinter`, `pytest`, and `matplotlib`.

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
| `park.jones.assetvault.py` | thin GUI entry point, name in filename |
| `tests/` | pytest suite and fixtures |
| `docs/devnotes/park.jones.assetvault.psd.md` | product contract |
| `ai.log/stgN.md` | word-for-word prompt logs per stage |
| `docs/deliverables/` | final write-up, PDF, and test files |

## Per-version features

- v0.7: fixtures. Frozen `tests/fixtures/` plus `tests/test_fixtures.py`.
- v0.6: benchmark. `benchmark_app.py` plus `tests/test_benchmark_app.py`.
- v0.5: GUI. `gui_app.py` and `park.jones.assetvault.py` plus `details_summary` tests.
- v0.4: converter. `inventory_store.py` and `convert_app.py` plus tests.
- v0.3: generator. `generate_test_data.py` plus `tests/test_generate_test_data.py`.
- v0.2: shared core. `asset_core.py` plus `tests/test_asset_core.py`.
- v0.1: scaffold. Authority docs, psd, build plan, prompt-log standard,
  environment, and README.
