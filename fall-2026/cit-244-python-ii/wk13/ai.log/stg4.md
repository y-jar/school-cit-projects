# Stage 4: inventory store and converter

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Build `inventory_store.py` (JSON save and load) and
  `convert_app.py` (multi-file CSV to JSON with a quarantine report), and
  prove them with `tests/test_inventory_store.py` and
  `tests/test_convert_app.py`.
- Files allowed: `inventory_store.py`, `convert_app.py`,
  `tests/test_inventory_store.py`, `tests/test_convert_app.py`.
- Done when: `python3 convert_app.py provided.info/inventory.provided/*.csv
  --out data/inventory.json` produces 15 valid records, a zero-quarantine
  report, and a JSON that reloads with 15 records; the dirty fixtures
  produce the documented counts.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2.

## AI Output

Wrote `inventory_store.py` (version 0.4) with the `Inventory` dataclass and
`save_inventory`/`load_inventory` that round-trip the psd section 5.3 shape
and raise `InventoryError` on mismatched or malformed files. Wrote
`convert_app.py` (version 0.4) with name-then-signature type detection,
per-row `Type`/`AssetType` override, blank and extra-cell handling, the
first-wins merge, the `rejected_rows.csv` quarantine report, and the
`inventory.json` write. Removed the `rows_read` increment from
`asset_core.merge_records` so the converter owns that count. Wrote 7 store
tests and 14 converter tests. Two fixture tests failed first because their
helpers converted before generating fixtures, and the all_problems fixture
accidentally triggered a duplicate_record; both were fixed. Ran the
converter on the provided files: 15 valid, 0 quarantined. Full suite: 125
passed. Logged the real output in `results.md`.

Command output (real):

```text
files read: 3
rows read: 15
valid: 15
quarantined: 0
...
storage converted: 5
```

```text
============================= 125 passed in 0.11s ==============================
```

---------------------------------
