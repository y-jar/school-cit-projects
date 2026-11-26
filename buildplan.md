# build plan - AssetVault (CIT 244 wk13)

<!-- version: 0.2 -->

<!--
MODEL INSTRUCTION
This is the stage order. Do not skip stages and do not combine stages into
one prompt. Each stage names the files you may touch, the behavior to add,
and the checks that prove the stage is done.
BUILD ROLE: the implementation contract between Jar and the model.
DELIVER ROLE: the timeline quoted in the write-up appendix.
-->

## Locked decisions

These are Jar's decisions, not model suggestions. If a later prompt conflicts,
stop and ask Jar.

- Project root: `wk13/`. `provided.info/` is read-only input.
- App name: AssetVault. Deliverable basename: `park.jones.assetvaultwk13`.
- Runtime: Python 3.13. Standard library first, Tkinter for the GUI, built-in
  `csv` and `json` for files. Matplotlib is optional and only for charts.
- Environment: `shell.nix` supplies Python with `tkinter`, `pytest`, and
  `matplotlib`.
- Storage: a portable JSON file. No database, no server, no network.
- Schema: strict base fields plus a `details` dictionary per asset type, as
  written in the psd. No extra base fields without Jar's approval.
- Duplicates: first record for an `asset_id` wins in import order. Later
  duplicates are quarantined to `rejected_rows.csv` and counted.
- Multi-file input: the converter accepts several CSVs in one run. Asset
  type comes from the file name, then from the column signature.
- Test data: `generate_test_data.py` makes 500 rows per type for small
  tests and about 5000 combined rows for benchmarks, with a fixed seed.
- Prompt logs: one word-for-word file per stage at `ai.log/stgN.md`.
- Deliverables: `docs/deliverables/park.jones.assetvaultwk13.md` plus `.pdf`,
  and test files under `docs/deliverables/testfiles/`.

## Current progress (2026-11-23)

- Stage 1: scaffold docs. The authority docs, psd, build plan, and prompt
  log standard are written in this pass. No application code yet.
- Stage 2: shared core. `asset_core.py` and `tests/test_asset_core.py` are
  done; the suite passes 93/93. Logged in `ai.log/stg2.md` and `results.md`.
- Stage 3: synthetic generator. `generate_test_data.py` and its tests are
  done; full suite passes 104/104. Logged in `ai.log/stg3.md`.
- Stage 4: store and converter. `inventory_store.py`, `convert_app.py`, and
  their tests are done; full suite passes 125/125. The provided files
  convert to 15 records. Logged in `ai.log/stg4.md`.
- Stage 5: GUI. `gui_app.py` and `park.jones.assetvault.py` are done; full
  suite passes 128/128. The window builds, loads, searches, and filters.
  Logged in `ai.log/stg5.md`.
- Stage 6: benchmark. `benchmark_app.py` and its tests are done; full suite
  passes 136/136. Ran the 5000-record benchmark in 47.83s. Logged in
  `ai.log/stg6.md`.
- Stage 7: fixtures and full suite. Frozen fixtures under `tests/fixtures/`
  and `tests/test_fixtures.py` are done; full suite passes 153/153. Logged
  in `ai.log/stg7.md`.
- Stage 8: packaging. The deliverable Markdown and testfiles are written;
  the PDF is a manual CherryTree export. Logged in `ai.log/stg8.md`.
- Stage 9: Jar's revisions. Popup focus hardening, dark theme, scored
  auto-category detection with a chooser, and CSV and SQL export. Full suite
  passes 161/161. Logged in `ai.log/stg9.md`.
- Stage 10: deliverable polish. Boss-facing charts, a tidied write-up, and
  a pandoc + xelatex PDF. Full suite passes 164/164. Logged in
  `ai.log/stg10.md`.

## Environment facts already checked

- Host `python3` is 3.13.17 and has `tkinter` 8.6 and `matplotlib` 3.10.9.
- Host `python3` has no `pytest`; use `nix-shell`.
- `nix-shell` is at `/run/current-system/sw/bin/nix-shell`.
- `provided.info/inventory.provided/Computers.csv`: 5 data rows, 11 columns.
- `provided.info/inventory.provided/Printers.csv`: 5 data rows, 10 columns.
- `provided.info/inventory.provided/Servers.csv`: 5 data rows, 12 columns.
- No `.git` exists in `wk13/` yet. Do not run `git init` unless Jar asks.

## PRE-STEP: environment and repo

1. Read `STANDARDS.md`, `AIREADTHIS.md`, `AGENTS.md`, this file, and
   `docs/devnotes/park.jones.assetvault.psd.md`.
2. Run the environment check:
   ```bash
   nix-shell --run 'python3 -c "import tkinter, pytest, matplotlib; print(tkinter.TkVersion, pytest.__version__, matplotlib.__version__)"'
   ```
3. Confirm the provided inputs exist:
   ```bash
   wc -l provided.info/inventory.provided/*.csv
   ```
4. **Done when:** the versions print and the three CSVs are present. Do not
   start a schema rule until this passes.

## Stage 1: scaffold docs and psd

Files: `AGENTS.md`, `STANDARDS.md`, `AIREADTHIS.md`, `buildplan.md`,
`dev-expectations.md`, `README.md`, `results.md`, `requirements.txt`,
`shell.nix`, `.gitignore`, `docs/devnotes/park.jones.assetvault.psd.md`,
`ai.log/stg1.md`.

1. Copy the wk10 workflow docs and strip every CleanDesk and employee-data
   reference.
2. Replace the employee schema with the AssetVault base plus details schema.
3. Add the per-stage prompt-log standard.
4. Fill the psd sections for all four assignment parts.
5. Create a skeleton `results.md` with no fake runs.
6. Log this stage's prompt word for word in `ai.log/stg1.md`.

**Done when:** every file above exists, the psd has no placeholders, and Jar
has reviewed the schema mapping and the open decisions.

## Stage 2: shared core

Files: `asset_core.py`, `tests/test_asset_core.py`.

1. Define `BASE_FIELDS`, `ASSET_TYPES`, `STATUS_VALUES`, and
   `TYPE_DETAIL_FIELDS` in one place.
2. Implement `normalize_asset_type(value)` for casing, plurals, and codes
   such as `PC` and `SRV`.
3. Implement `normalize_text`, `parse_date`, `parse_ip`, `parse_int`,
   `parse_bool`, and `storage_tb_to_gb`. Invalid values return `None` and
   add a validation error.
4. Implement `build_record(source_row, asset_type, source_file)` that maps
   every provided column to the unified schema, converts server `Storage_TB`
   to GB, and attaches provenance.
5. Implement `validate_record(record)` that returns a list of errors for
   missing `asset_id`, unknown `asset_type`, bad dates, bad IPs, and bad
   numeric values.
6. Implement the first-wins collision check and the duplicate-content check.
7. Implement an `ImportReport` that counts valid, skipped, quarantined,
   duplicate id, duplicate content, and invalid field rows.
8. Every rule gets at least one positive and one negative test.

**Done when:**
```bash
nix-shell --run 'python3 -m pytest tests/test_asset_core.py -v'
```
passes, and `Computers.csv`, `Printers.csv`, and `Servers.csv` each map to
records with the exact keys from the psd.

## Stage 3: synthetic data generator

Files: `generate_test_data.py`, `tests/test_generate_test_data.py`.

1. Accept `--count`, `--type`, `--out`, and `--seed` arguments.
2. Emit the provided headers for computers, printers, and servers.
3. Make realistic values: asset tags, manufacturers, models, CPUs, RAM,
   storage, operating systems, locations, users, dates, IPs, printer types,
   page counts, racks, and warranty dates.
4. Small tier: 500 rows per type under `data/generated/small/`.
5. Benchmark tier: about 5000 combined rows under `data/generated/benchmark/`.
6. Fixtures tier: dirty files for duplicate id, duplicate content, missing
   required, bad date, bad IP, unknown type, mixed type casing, empty file,
   header-only file, unexpected columns, and extra cells.
7. The same seed produces the same rows. A test asserts row counts and
   headers.

**Done when:**
```bash
nix-shell --run 'python3 generate_test_data.py --preset all'
nix-shell --run 'python3 -m pytest tests/test_generate_test_data.py -v'
```
produces the three tiers and passes.

## Stage 4: inventory store and converter

Files: `inventory_store.py`, `convert_app.py`,
`tests/test_inventory_store.py`, `tests/test_convert_app.py`.

1. `Inventory` holds `assets: dict[str, dict]` and `order: list[str]`.
2. `save_inventory` writes `{"schema_version", "assets", "order", "meta"}`
   and `load_inventory` round-trips it.
3. `convert_app.py` accepts one or more CSV paths and an output path.
4. Detect asset type from the file name, then from the column signature.
5. Build records with `asset_core.build_record`, validate them, apply the
   first-wins rule, and collect the `ImportReport`.
6. Write `inventory.json` and `rejected_rows.csv`. The rejected file keeps
   the original row plus `_errors`, `_source_file`, and `_source_line`.
7. Print a readable report: files read, rows read, valid, skipped,
   quarantined, duplicates, and remaining invalid fields.
8. The converter never writes into `provided.info/`.

**Done when:**
```bash
nix-shell --run 'python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json'
```
produces 15 valid records from the three provided files, a zero-quarantine
report, and a JSON file that reloads with 15 records. The dirty fixtures
produce the documented quarantine counts.

## Stage 5: inventory management GUI

Files: `gui_app.py`, `park.jones.assetvault.py`.

1. The window opens with a toolbar, a table, a statistics panel, and a
   status bar.
2. Toolbar: Open CSV(s), Load Inventory, Save Inventory, Add, Edit, Delete,
   search entry, type filter, status filter.
3. The table uses a ttk Treeview with columns for the base fields and a
   summary of the details.
4. Live search matches `asset_id`, `hostname_or_name`, `department`,
   `location`, `assigned_to`, and details values, case-insensitive.
5. The statistics panel shows total assets, counts and percentages by type
   and status, warranties expiring within 90 days, and records missing a
   location or owner.
6. Add and Edit open a form with base fields plus the type-specific fields
   for the selected type.
7. Delete asks for confirmation.
8. Unsaved changes show `*` in the title and prompt on close.
9. The entry point stays thin and prints a helpful message if Tkinter is
   missing.

**Done when:**
```bash
nix-shell --run 'python3 park.jones.assetvault.py'
```
opens the window, loads `data/inventory.json`, searches, filters, adds,
edits, deletes, and saves. Screenshots go to the deliverable image folder.

## Stage 6: search and sort benchmark

Files: `benchmark_app.py`, `tests/test_benchmark_app.py`.

1. Load an inventory JSON file.
2. Search: linear scan on a list, binary search on ids sorted once, and dict
   lookup by `asset_id`. Also linear search on a non-id field.
3. Sort: implement bubble, insertion, merge, and quick sort, and compare
   against Python's Timsort through `sorted`.
4. Sort keys: `asset_id` (string), `ram_gb` (numeric), and `purchase_date`
   (date string).
5. Sizes: 100, 500, 1000, 2500, and 5000 records, sampled from the loaded
   inventory.
6. Run several trials per size with `time.perf_counter` and report mean and
   median.
7. Print clean console tables and write `benchmark_results.csv` and
   `benchmark_results.json`.
8. Generate matplotlib charts when matplotlib is available; skip cleanly
   when it is not.
9. Tests assert that every algorithm returns the same order on small lists,
   not that one is faster.

**Done when:**
```bash
nix-shell --run 'python3 benchmark_app.py data/inventory.json'
nix-shell --run 'python3 -m pytest tests/test_benchmark_app.py -v'
```
writes both result files, prints the tables, and passes the correctness
tests.

## Stage 7: full test suite and fixtures

Files: `tests/`, `tests/fixtures/README.md`, `results.md`.

1. Add fixture CSVs under `tests/fixtures/` with documented counts.
2. Add exact-count tests for the provided files, the generated small set,
   and every dirty fixture.
3. Add JSON round-trip tests.
4. Add a test that the converter never writes to `provided.info/`.
5. Run the full suite and log the real output in `results.md`.

**Done when:**
```bash
nix-shell --run 'python3 -m pytest -v'
```
is green and every fixture count is asserted, not eyeballed.

## Stage 8: packaging and deliverable

Files: `docs/deliverables/park.jones.assetvaultwk13.md`,
`docs/deliverables/park.jones.assetvaultwk13.pdf`,
`docs/deliverables/testfiles/`, `README.md`, `results.md`, `ai.log/`.

1. Copy the generated CSVs, `inventory.json`, `rejected_rows.csv`, and the
   benchmark result files to `docs/deliverables/testfiles/`.
2. Copy screenshots to the deliverable image folder.
3. Fill the write-up section by section. Cite `[file.py:line]` for every
   behavior.
4. Export the Markdown or CherryTree node to the PDF.
5. Update `README.md`, `results.md`, and the current `ai.log/stgN.md`.
6. Run the full suite one last time and paste the real output into the
   appendix.

**Done when:** the PDF exists, the test files exist, the inventory JSON
exists, and the last `results.md` run is green.

## notes for local and cloud models

- Paste file contents explicitly, one file per prompt.
- You run the commands. Paste the output back. Never invent it.
- Read every generated line before running it.
- Append to the current `ai.log/stgN.md` as you go.
- The provided data is the schema evidence. Do not edit it.
- If a rule would change a value and the psd does not authorize it, stop and
  ask Jar.
