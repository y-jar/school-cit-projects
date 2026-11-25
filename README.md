# README - AssetVault

CIT 244 Python II, week 13. A unified IT asset inventory system that
consolidates computer, printer, and server spreadsheets into one portable
JSON file, plus a management GUI and a search and sort benchmark app.

<!-- version: 0.1 -->

## Status

v0.1 scaffold. The authority docs, product specification, build plan, and
per-stage prompt-log standard are in place. No application code, generated
data, or tests exist yet. The next stage is `asset_core.py`.

## What the assignment asks for

| Part | Deliverable | Planned module |
|------|-------------|----------------|
| 1 | Schema analysis and design | `docs/devnotes/park.jones.assetvault.psd.md` |
| 2 | CSV to JSON conversion utility | `convert_app.py` plus `asset_core.py`, `inventory_store.py` |
| 3 | Inventory management GUI | `gui_app.py`, `park.jones.assetvault.py` |
| 4 | Search and sort benchmark | `benchmark_app.py` |

## Run

The apps are not built yet. Once they land, the commands will be:

```bash
nix-shell
python3 park.jones.assetvault.py
python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
python3 benchmark_app.py data/inventory.json
python3 -m pytest -v
```

`shell.nix` supplies Python with `tkinter`, `pytest`, and `matplotlib`.

## Data safety

- `provided.info/` is read-only. The converter never writes there.
- The inventory is a JSON file. No database is used.
- Generated test data lives under `data/generated/` and is not source.
- The GUI warns before deleting a record and before closing with unsaved
  changes.

## Module map (planned)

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

- v0.1: scaffold. Authority docs, psd, build plan, prompt-log standard,
  environment, and README.
