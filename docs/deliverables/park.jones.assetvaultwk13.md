# AssetVault - CIT 244 Python II, Week 13

<!-- version: 0.1 -->

| Field | Value |
|-------|-------|
| Course / week | CIT 244: Python II, week 13 |
| Student | Jones Park |
| Project | AssetVault: unified IT asset inventory |
| Versions covered | v0.1 through v0.7 |
| Date | 2026-11-25 |
| Environment | Python 3.13.17, Tkinter 8.6, pytest 9.0.3, matplotlib 3.10.9, via `shell.nix` |
| Model used | opencode-go/deepseek-v4-pro |
| Tests | 153 passed (full suite) |

## Table of contents

1. Overview
2. Part 1: schema analysis and design
3. Part 2: data conversion utility
4. Part 3: inventory management GUI
5. Part 4: data structure and algorithm analysis
6. Thoughts and prompt timeline
7. Test results summary
8. Limitations and reflection
9. Appendix

## 1. Overview

AssetVault consolidates three legacy spreadsheets (computers, printers,
servers) into one portable JSON inventory, then provides three applications
on top of that inventory: a conversion utility, a management GUI, and a
search and sort benchmark. A shared module owns the schema so no
application duplicates a rule.

| Part | Application | Modules |
|------|-------------|---------|
| 1 | Schema analysis and design | `docs/devnotes/park.jones.assetvault.psd.md` |
| 2 | Data conversion utility | `asset_core.py`, `inventory_store.py`, `convert_app.py` |
| 3 | Inventory management GUI | `gui_app.py`, `park.jones.assetvault.py` |
| 4 | Data structure and algorithm analysis | `benchmark_app.py` |

The provided inputs are three CSVs with 5 data rows each (11, 10, and 12
columns), and they are read-only. The generator `generate_test_data.py`
produces 500 rows per type for testing and about 5000 combined rows for the
benchmark, with a fixed seed.

## 2. Part 1: schema analysis and design

### 2.1 Common fields

Every file shares `AssetTag`, `Manufacturer`, `Model`, and `SerialNumber`.
Computers and printers share `Location`; computers and servers share `CPU`,
`RAM_GB`, storage, and `OperatingSystem`; printers and servers share
`IPAddress`. Fields unique to one file are `PurchaseDate` and `AssignedTo`
(computers), `PrinterType`, `TonerModel`, `NetworkPort`, and
`MonthlyPageCount` (printers), and `Rack`, `VirtualizationHost`, and
`WarrantyExpiration` (servers).

### 2.2 Unified schema

The design is core plus extension. Every asset shares the base fields, and
fields that only make sense for one type live in a `details` dictionary.
`asset_id` and `asset_type` are required; every other field may be `null`.
The constants live in `asset_core.py:35` (base fields) and
`asset_core.py:65` (detail keys).

Base fields (`asset_core.py:35`):

| Field | Rule |
|-------|------|
| `asset_id` | trimmed source tag |
| `asset_type` | `computer`, `printer`, or `server` |
| `hostname_or_name` | manufacturer and model joined, else model, else asset_id |
| `manufacturer`, `model`, `serial_number` | direct copies |
| `department` | null in the provided data |
| `location` | room or site |
| `status` | `active`, `in-stock`, `maintenance`, `retired`; default `active` |
| `purchase_date`, `warranty_end` | ISO `YYYY-MM-DD` |
| `assigned_to` | person or team |
| `details` | type-specific fields |
| `source_file`, `source_line`, `imported_at` | provenance |

Detail keys (`asset_core.py:65`):

| Type | Detail keys |
|------|-------------|
| computer | `os`, `cpu`, `ram_gb`, `storage_gb` |
| printer | `ip_address`, `printer_type`, `toner_model`, `network_port`, `is_color`, `is_networked`, `page_count` |
| server | `ip_address`, `os`, `cpu`, `cpu_cores`, `ram_gb`, `storage_gb`, `rack_unit`, `role` |

### 2.3 Source mapping

Every provided column maps to a base or detail key. Servers store
`Storage_TB`, which converts to `details.storage_gb` in GB
(`asset_core.py:263`). The full mapping is in the psd section 4.4 and is
implemented in `build_record` (`asset_core.py:315`).

| Unified key | Computers | Printers | Servers |
|-------------|-----------|----------|---------|
| `asset_id` | `AssetTag` | `AssetTag` | `AssetTag` |
| `manufacturer` | `Manufacturer` | `Manufacturer` | `Manufacturer` |
| `model` | `Model` | `Model` | `Model` |
| `serial_number` | `SerialNumber` | `SerialNumber` | `SerialNumber` |
| `location` | `Location` | `Location` | null |
| `purchase_date` | `PurchaseDate` | null | null |
| `warranty_end` | null | null | `WarrantyExpiration` |
| `assigned_to` | `AssignedTo` | null | null |
| `details.os` | `OperatingSystem` | null | `OperatingSystem` |
| `details.cpu` | `CPU` | null | `CPU` |
| `details.ram_gb` | `RAM_GB` | null | `RAM_GB` |
| `details.storage_gb` | `Storage_GB` | null | `Storage_TB` converted |
| `details.ip_address` | null | `IPAddress` | `IPAddress` |
| `details.printer_type` | null | `PrinterType` | null |
| `details.toner_model` | null | `TonerModel` | null |
| `details.network_port` | null | `NetworkPort` | null |
| `details.page_count` | null | `MonthlyPageCount` | null |
| `details.rack_unit` | null | null | `Rack` |
| `details.role` | null | null | `VirtualizationHost` |

### 2.4 Normalization and validation

Normalization is centralized in `asset_core.py`. `normalize_asset_type`
(`asset_core.py:156`) maps casing, plural, and coded forms (`PC`, `SRV`) to
the canonical three. `normalize_text` (`asset_core.py:164`) trims and
collapses whitespace and turns empty into `null`. `parse_date`
(`asset_core.py:200`) accepts `YYYY-MM-DD`, `MM/DD/YYYY` (month first), and
`DD-Mon-YYYY`. `parse_ip` (`asset_core.py:217`) validates IPv4 with
`ipaddress`. `parse_int` (`asset_core.py:231`) rejects floats, units, and
negatives. `parse_bool` (`asset_core.py:248`) accepts `yes/no/true/false/1/0/y/n`.
`storage_tb_to_gb` (`asset_core.py:263`) multiplies TB by 1024 and rounds.

Validation (`validate_record`, `asset_core.py:447`) checks the required
identity, ISO dates, IPv4, integer and boolean detail values, and that the
detail dictionary carries exactly the keys for its type. It returns a list
of error codes instead of raising on the first bad cell.

### 2.5 Provenance and collisions

Every accepted record stores `source_file`, `source_line`, and `imported_at`
(`asset_core.py:52`). Duplicate handling uses the first record for an
`asset_id` as the winner (`merge_records`, `asset_core.py:589`). A later row
with the same id is `duplicate_asset_id`; a later row whose content matches
an accepted record but has a different id is `duplicate_record`. The
content fingerprint (`asset_core.py:503`) excludes `asset_id` and
provenance so two identical rows under different tags still collide.

### 2.6 Verification

A worked example record appears in the psd section 4.10. The mapping is
verified in code by `test_provided_csv_maps_with_exact_keys`, which asserts
every provided file maps to the exact base and detail key sets, and by
`test_base_fields_match_psd` and `test_type_detail_fields_match_psd`.

## 3. Part 2: data conversion utility

### 3.1 In-memory structure

The inventory is a small object with two structures plus metadata
(`Inventory`, `inventory_store.py:39`):

```
Inventory
  assets: dict[str, dict]    key is asset_id, value is one record
  order:  list[str]          asset_id values in import order
  meta:   dict               source files, import order, counts
```

The dictionary answers "where is this id" in O(1) average time and prevents
accidental duplicate ids. The list preserves import order and gives the
sorting and searching benchmark a natural list to work on. The trade-off is
that the two structures must stay in sync, which the loader checks on every
load (`load_inventory`, `inventory_store.py:92`).

### 3.2 Conversion flow

The converter (`convert_app.py:90`) runs: detect type, read rows, build and
validate each record, apply the first-wins rule, then write the inventory
and the quarantine report. Type detection is name first, then column
signature (`detect_type_from_name`, `convert_app.py:38`, and
`detect_type_from_signature`, `convert_app.py:47`). A `Type` or `AssetType`
column, when present, wins for that row.

### 3.3 Quarantine report

Bad rows never crash the app and never silently overwrite good data. They
are counted in an `ImportReport` (`asset_core.py:518`) and written to
`rejected_rows.csv` with the original source columns plus `_errors`,
`_source_file`, and `_source_line`.

### 3.4 Result

Running the converter on the three provided files produced 15 valid
records, zero quarantined, and a JSON that reloads with 15 records:

```text
files read: 3
rows read: 15
valid: 15
quarantined: 0
storage converted: 5
```

The output file `data/inventory.json` is copied to
`docs/deliverables/testfiles/inventory.json`, and `rejected_rows.csv` shows
the header-only zero-quarantine result. The dirty fixtures under
`docs/deliverables/testfiles/fixtures/` reproduce the documented quarantine
counts exactly.

## 4. Part 3: inventory management GUI

The GUI (`AssetVaultApp`, `gui_app.py:302`) is a Tkinter and ttk window
with a toolbar, a statistics panel, a Treeview table, and a status bar.

### 4.1 Features

- Open CSV(s), Load Inventory, Save Inventory, Add, Edit, Delete
- free-text search across `asset_id`, `hostname_or_name`, `department`,
  `location`, `assigned_to`, and detail values, case-insensitive
- type filter (All / Computer / Printer / Server) and status filter
- statistics: total assets, counts and percentages by type and status,
  warranties expiring within 90 days, records missing a location or owner
- dirty-state title marker and a close prompt for unsaved changes
- a modal add/edit form (`AssetForm`, `gui_app.py:129`) that builds records
  with the `asset_core` normalizers and validates with `validate_record`

The view never owns schema rules. It imports the schema, the store, and the
converter, and reuses `derive_hostname`, `derive_is_color`, and
`derive_is_networked` from `asset_core.py`.

### 4.2 Manual checks

The window was built on the host display and loaded the 15-record
inventory. Search for a location matched 2 records, the Server filter
matched 5, the Active status filter matched 15, and the statistics panel
reported "Total assets: 15". A screenshot is saved at
`docs/deliverables/imgbin/gui_main.png`.

## 5. Part 4: data structure and algorithm analysis

The benchmark harness (`run_benchmark`, `benchmark_app.py:199`) loads an
inventory JSON and times three searches and five sorts over record counts
of 100, 500, 1000, 2500, and 5000, with five trials per size and a warm-up.
Inputs are shuffled so the sort measurements do not start from sorted data.

### 5.1 Searches

- `linear_search`: O(n) baseline on a list
- `binary_search`: O(log n) on a list sorted once by `asset_id`
- `dict_lookup`: O(1) average on the primary dict
- `linear_search` by `location`: a realistic non-id search

### 5.2 Sorts

Bubble, insertion, merge, quick (median-of-three pivot,
`benchmark_app.py:144`), and Timsort through `sorted`
(`benchmark_app.py:178`). Sort keys are `asset_id` (string), `ram_gb`
(numeric, missing sorts as -1), and `purchase_date` (ISO string).

### 5.3 Results

Median times in milliseconds, real run over the 5000-record inventory:

```text
=== search ===
algorithm      key                   100        500       1000       2500       5000
linear_id      asset_id            0.003      0.011      0.024      0.065      0.146
binary_id      asset_id            0.001      0.001      0.001      0.002      0.002
dict_id        asset_id            0.000      0.000      0.000      0.000      0.000
linear_field   location            0.000      0.000      0.000      0.000      0.000

=== sort ===
algorithm      key                   100        500       1000       2500       5000
bubble         asset_id            0.430     11.759     51.251    335.259   1470.182
bubble         ram_gb              0.692     18.400     75.802    527.109   2251.278
bubble         purchase_date       0.419     11.171     47.227    318.357   1369.205
insertion      asset_id            0.213      5.811     24.967    160.981    667.850
insertion      ram_gb              0.311      7.623     32.570    199.849    836.558
insertion      purchase_date       0.162      4.001     16.287    104.857    422.362
merge          asset_id            0.097      0.610      1.319      3.783      8.276
merge          ram_gb              0.124      0.791      1.746      4.991     11.064
merge          purchase_date       0.095      0.594      1.299      3.758      8.169
quick          asset_id            0.053      0.378      0.877      2.478      5.664
quick          ram_gb              0.116      1.784      6.582     41.131    162.938
quick          purchase_date       0.151      2.714     10.411     56.550    240.362
timsort        asset_id            0.005      0.038      0.099      0.308      0.732
timsort        ram_gb              0.008      0.039      0.081      0.267      0.604
timsort        purchase_date       0.006      0.034      0.082      0.248      0.523
```

The full results are in `benchmark_results.csv` and
`benchmark_results.json`, and the charts are `benchmark_results_search.png`
and `benchmark_results_sort.png`.

### 5.4 Analysis

- Dict lookup beats linear search by a wide margin because a hash table
  computes the slot directly, while linear search visits every record.
- Binary search needs a sorted list; the one-time sort is its setup cost,
  after which lookups are O(log n). The sort cost is visible in the sort
  table.
- Bubble sort becomes impractical at 5000 records, taking well over a
  second where merge and quick sort finish in a few milliseconds.
- Timsort, Python's built-in, is consistently the fastest because it is a
  tuned C implementation, not because its asymptotic class differs from
  merge sort.
- Quick sort degrades on `ram_gb` and `purchase_date` because those keys
  have low cardinality (ram_gb is only 64, 128, or 256), which unbalances
  the median-of-three partition toward O(n^2).
- Timings vary between trials from OS scheduling, so the report uses the
  median of five trials rather than a single sample.

## 6. Thoughts and prompt timeline

Every prompt and an accurate response summary are logged word for word in
`ai.log/stg1.md` through `ai.log/stg7.md`. The session opened with a
planning prompt that produced the stage-based plan, and Jar approved it,
resolving the open decisions (frozen fixtures, a required benchmark
inventory, a manual CherryTree PDF export, per-stage version bumps, and the
`docs/deliverables/imgbin/` screenshot folder). Each stage then landed one
module plus its tests.

## 7. Test results summary

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| core | schema, normalize, parse, build, validate, collisions | test_base_fields_match_psd, test_build_record_computer, test_merge_records_first_wins | PASSED |
| generator | counts, headers, determinism | test_small_preset_produces_three_files, test_same_seed_is_deterministic | PASSED |
| store | round-trip, errors | test_save_and_load_round_trip, test_load_mismatched_keys_and_order_raises | PASSED |
| convert | provided files, quarantine | test_provided_files_convert_to_15_records, test_fixture_all_problems | PASSED |
| gui | details summary | test_details_summary_computer | PASSED |
| benchmark | sort order, search targets | test_sort_algorithms_match_timsort_by_asset_id, test_dict_lookup_found_and_missing | PASSED |
| fixtures | exact counts, safety | test_frozen_fixture_counts, test_converter_never_writes_to_provided | PASSED |

The full suite is green:

```text
============================= 153 passed in 0.15s ==============================
```

## 8. Limitations and reflection

- All provided columns are preserved, so no legacy data is dropped.
- `department`, `status`, and several dates are not in the provided files,
  so `status` defaults to `active` and the others stay `null`.
- `cpu_cores` cannot be derived from the CPU strings, so it stays `null`.
- Server storage is converted from TB to GB with rounding.
- Slash dates are read month first, matching the US convention.
- The JSON is rewritten as a whole file, which is fine at this scale.
- Quick sort degrades on low-cardinality keys, as the results show.
- The GUI screenshot was captured but not visually verified by the model.

What I would do differently: pin a faster pivot strategy for quick sort on
duplicate-heavy keys, and consider an optimized bubble sort with an early
exit flag so the sorted-case cost is visible in the numbers.

## 9. Appendix

### 9.1 Problems and fixes

| Problem | Fix |
|---------|-----|
| Server storage test assumed one TB value for all rows | assert `round(Storage_TB * 1024)` per row |
| all_problems fixture row reused row-one content | gave it distinct content |
| GUI fixture helpers converted before generating fixtures | `_convert_fixture` generates the tier first |
| Quick sort mis-sorted equal-key lists | rewrote with a median-of-three Lomuto partition |
| benchmark JSON dump failed on tuple summary keys | serialize the summary as a sorted list |

### 9.2 Files touched

| File | Purpose |
|------|---------|
| `asset_core.py` | schema, normalization, validation, provenance, collisions |
| `inventory_store.py` | JSON save and load |
| `convert_app.py` | multi-file CSV to JSON and quarantine |
| `gui_app.py`, `park.jones.assetvault.py` | Tkinter manager and entry point |
| `benchmark_app.py` | search and sort harness |
| `generate_test_data.py` | synthetic CSV generator |
| `tests/` | 153-test pytest suite and frozen fixtures |
| `ai.log/stg1.md` through `stg7.md` | word-for-word prompt logs |
| `results.md` | full life-cycle test log |

### 9.3 How to run

```bash
nix-shell
python3 park.jones.assetvault.py
python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
python3 benchmark_app.py data/generated/benchmark/inventory.json
python3 -m pytest -v
```
