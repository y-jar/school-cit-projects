# Product Specification Document: AssetVault

<!-- version: 0.3 -->

<!--
MODEL INSTRUCTION
This is the product contract. Implement only what is written here.
BUILD ROLE: every rule, field, and UI behavior in the code must trace to a
numbered section below. If a requirement is missing or contradictory, stop
and ask Jar.
DELIVER ROLE: cite section numbers in the code review and test summary.
-->

| Field | Value |
|-------|-------|
| Course / week | CIT 244: Python II, week 13 |
| Student | Park, Jones |
| Project | AssetVault: unified IT asset inventory |
| Document version | 0.3 |
| Date | 2026-11-23 |
| Runtime | Python 3.13, Tkinter, standard library first |
| Test runner | pytest through `shell.nix` |
| Model used | opencode / deepseek-v4.1-flash-free |

## 1. Project overview

AssetVault consolidates separate computer, printer, and server spreadsheets
into one portable JSON inventory, then provides three applications on top of
that inventory:

1. a data conversion utility that reads one or more legacy CSV files,
   validates and normalizes every row, records provenance, and writes
   `inventory.json` plus a quarantine report
2. an inventory management GUI that loads, searches, filters, adds, edits,
   deletes, and saves the inventory, and shows statistics
3. a benchmark application that measures several search and sort algorithms
   against the saved inventory at several record counts

A shared module, `asset_core.py`, owns the schema, normalization, validation,
provenance, and collision rules. The converter, the GUI, and the benchmark
app import it. No application duplicates those rules.

The assignment text lives in `provided.info/prompt.professor.md`. The sample
inputs live in `provided.info/inventory.provided/` and are read-only:

| File | Data rows | Columns |
|------|-----------|---------|
| `Computers.csv` | 5 | 11 |
| `Printers.csv` | 5 | 10 |
| `Servers.csv` | 5 | 12 |

This document is the product contract for all four assignment parts. It is
written before feature code, as the wk10 workflow requires.

## 2. Goals and non-goals

### 2.1 Goals

- Design one schema that represents computers, printers, and servers without
  losing the fields the assignment cares about.
- Convert several messy legacy CSVs into one clean, portable JSON file.
- Validate every row and quarantine bad rows instead of crashing or silently
  overwriting good data.
- Make every record traceable to its source file and import time.
- Provide a usable desktop GUI with search, filters, statistics, and safe
  editing.
- Measure real search and sort behavior at several record counts and explain
  the results.
- Stay portable: no database, no server, no network, no required pip install.

### 2.2 Non-goals

- No database, by assignment requirement.
- No multi-user or concurrent editing.
- No cloud sync or network access.
- No Excel file support. Legacy files must be CSV.
- No automatic invention of missing values beyond documented defaults.
- No machine learning or statistical outlier detection.
- No drag-and-drop file loading. Standard Tkinter has no native support.
- No schema changes at runtime. The schema is fixed by this document.

## 3. Assignment mapping

| Assignment part | AssetVault response | Sections |
|-----------------|---------------------|----------|
| Part 1: schema analysis and design | Unified base fields plus `details`, source mapping, normalization, provenance, collisions | 4 |
| Part 2: data conversion utility | `convert_app.py`, `asset_core.py`, `inventory_store.py`, JSON, quarantine report | 5, 6, 7 |
| Part 3: inventory management GUI | `gui_app.py`, `park.jones.assetvault.py`, Treeview, search, stats, safe save | 8 |
| Part 4: data structure and algorithm analysis | `benchmark_app.py`, linear, binary, and dict search, five sorts, timing, charts, analysis | 9 |

## 4. Part 1: Unified schema

### 4.1 Design principles

- **Core plus extension.** Every asset shares the same base fields. Fields
  that only make sense for one asset type live in a `details` dictionary.
- **One required identity.** `asset_id` and `asset_type` are required. Every
  other field may be `null` when the source does not supply it.
- **Stable keys.** Every record has the same base keys. Every type has the
  same detail keys for that type, even when the value is `null`.
- **Traceable.** Every record carries `source_file`, `source_line`, and
  `imported_at`.
- **No silent loss.** Every provided column maps to a base or detail key.
  A value that cannot be parsed becomes `null` and is reported, never
  dropped silently. Section 4.5 lists every column and where it lands.
- **No guessing.** A missing value stays `null`. A default is allowed only
  where this document names it.

### 4.2 Base fields

| Field | Type | Required | Rule |
|-------|------|----------|------|
| `asset_id` | string | yes | Trimmed source tag. Duplicate keys compare case-insensitively. |
| `asset_type` | string | yes | One of `computer`, `printer`, `server`, normalized per section 4.6. |
| `hostname_or_name` | string or null | no | Human-readable display name. `manufacturer` and `model` joined with one space, falling back to `model`, then `asset_id`. |
| `manufacturer` | string or null | no | Manufacturer name. |
| `model` | string or null | no | Model name without the manufacturer prefix. |
| `serial_number` | string or null | no | Manufacturer serial number. |
| `department` | string or null | no | Not present in the provided data, so `null`. |
| `location` | string or null | no | Room or site from the source. |
| `status` | string | no | One of `active`, `in-stock`, `maintenance`, `retired`. Default `active`. |
| `purchase_date` | ISO date string or null | no | `YYYY-MM-DD`. |
| `warranty_end` | ISO date string or null | no | `YYYY-MM-DD`. |
| `assigned_to` | string or null | no | Person or team. |
| `details` | object | yes | Type-specific fields from sections 4.3.1 to 4.3.3. |
| `source_file` | string | yes | Base file name of the source CSV. |
| `source_line` | integer | yes | Original CSV line, header is line 1. |
| `imported_at` | string | yes | UTC ISO 8601 timestamp. |

### 4.3 Type-specific details

#### 4.3.1 Computer details

| Key | Type | Rule |
|-----|------|------|
| `os` | string or null | Operating system. |
| `cpu` | string or null | CPU description as written. |
| `ram_gb` | integer or null | Non-negative whole gigabytes. |
| `storage_gb` | integer or null | Non-negative whole gigabytes. |

#### 4.3.2 Printer details

| Key | Type | Rule |
|-----|------|------|
| `ip_address` | string or null | Valid IPv4, canonical form. |
| `printer_type` | string or null | Raw printer type, for example `Laser`, `Inkjet`, `Multifunction`. |
| `toner_model` | string or null | Toner or ink cartridge model. |
| `network_port` | string or null | Network port label as written. |
| `is_color` | boolean or null | True when the printer type or model contains `color`. |
| `is_networked` | boolean or null | True when the source has a non-empty network port. |
| `page_count` | integer or null | Non-negative monthly page count. |

#### 4.3.3 Server details

| Key | Type | Rule |
|-----|------|------|
| `ip_address` | string or null | Valid IPv4, canonical form. |
| `os` | string or null | Operating system. |
| `cpu` | string or null | CPU description as written. |
| `cpu_cores` | integer or null | Not present in the provided data, so `null`. |
| `ram_gb` | integer or null | Non-negative whole gigabytes. |
| `storage_gb` | integer or null | Non-negative whole gigabytes, converted from `Storage_TB` when needed. |
| `rack_unit` | string or null | Rack label from the source. |
| `role` | string or null | `virtualization_host` or `standalone`, normalized from the virtualization flag. |

### 4.4 Source column mapping

Full mapping: every provided column maps to a key in sections 4.2 and 4.3.
The table shows where each provided column lands. A `null` means the source
file does not have that column.

| Unified key | Computers.csv | Printers.csv | Servers.csv |
|-------------|---------------|--------------|-------------|
| `asset_id` | `AssetTag` | `AssetTag` | `AssetTag` |
| `asset_type` | `computer` | `printer` | `server` |
| `hostname_or_name` | derived | derived | derived |
| `manufacturer` | `Manufacturer` | `Manufacturer` | `Manufacturer` |
| `model` | `Model` | `Model` | `Model` |
| `serial_number` | `SerialNumber` | `SerialNumber` | `SerialNumber` |
| `department` | `null` | `null` | `null` |
| `location` | `Location` | `Location` | `null` |
| `status` | `active` | `active` | `active` |
| `purchase_date` | `PurchaseDate` | `null` | `null` |
| `warranty_end` | `null` | `null` | `WarrantyExpiration` |
| `assigned_to` | `AssignedTo` | `null` | `null` |
| `details.os` | `OperatingSystem` | `null` | `OperatingSystem` |
| `details.cpu` | `CPU` | `null` | `CPU` |
| `details.ram_gb` | `RAM_GB` | `null` | `RAM_GB` |
| `details.storage_gb` | `Storage_GB` | `null` | `Storage_TB` converted |
| `details.ip_address` | `null` | `IPAddress` | `IPAddress` |
| `details.printer_type` | `null` | `PrinterType` | `null` |
| `details.toner_model` | `null` | `TonerModel` | `null` |
| `details.network_port` | `null` | `NetworkPort` | `null` |
| `details.is_color` | `null` | derived | `null` |
| `details.is_networked` | `null` | derived | `null` |
| `details.page_count` | `null` | `MonthlyPageCount` | `null` |
| `details.rack_unit` | `null` | `null` | `Rack` |
| `details.cpu_cores` | `null` | `null` | `null` |
| `details.role` | `null` | `null` | `VirtualizationHost` |

Derived rules:

- `hostname_or_name`: join `manufacturer` and `model` with one space when both
  are present, else use `model`, else use `asset_id`.
- `manufacturer`, `model`, and `serial_number`: direct copies for all three
  files.
- `storage_gb`: computers use `Storage_GB`; servers use `Storage_TB`
  multiplied by 1024 and rounded to the nearest whole GB; printers are
  `null`. Each conversion is counted as `storage_converted`.
- `cpu`: computers and servers use `CPU`; printers are `null`.
- `is_color`: true when `printer_type` or `model` contains `color`,
  case-insensitive, else false.
- `is_networked`: true when `network_port` is non-empty, else false.
- `role`: `Yes`, `true`, or `1` becomes `virtualization_host`; `No`, `false`,
  or `0` becomes `standalone`; anything else is `null`.

### 4.5 Column preservation and conversions

All provided columns are preserved. The table lists every column that needs
a conversion or a derived value instead of a direct copy.

| Column | Files | Handling |
|--------|-------|----------|
| `AssetTag` | all | `asset_id` |
| `Manufacturer` | all | `manufacturer` |
| `Model` | all | `model`, also part of `hostname_or_name` |
| `SerialNumber` | all | `serial_number` |
| `CPU` | computers, servers | `details.cpu` |
| `RAM_GB` | computers, servers | `details.ram_gb` |
| `Storage_GB` | computers | `details.storage_gb` |
| `Storage_TB` | servers | `details.storage_gb`, multiplied by 1024 |
| `OperatingSystem` | computers, servers | `details.os` |
| `IPAddress` | printers, servers | `details.ip_address` |
| `PrinterType` | printers | `details.printer_type`, also drives `is_color` |
| `TonerModel` | printers | `details.toner_model` |
| `NetworkPort` | printers | `details.network_port`, also drives `is_networked` |
| `MonthlyPageCount` | printers | `details.page_count` |
| `Rack` | servers | `details.rack_unit` |
| `VirtualizationHost` | servers | `details.role` |
| `PurchaseDate` | computers | `purchase_date` |
| `WarrantyExpiration` | servers | `warranty_end` |
| `Location` | computers, printers | `location` |
| `AssignedTo` | computers | `assigned_to` |

Values that the source does not contain:

- `department` is `null` because no file has a department column.
- `cpu_cores` is `null` because the CPU strings do not state core counts.
- `status` defaults to `active` because no file has a status column.
- Computer `warranty_end`, printer `purchase_date`, and server `location`
  are `null` because those files do not have those columns.

No provided column is dropped. A value that cannot be parsed becomes `null`
and is counted in the import report.

### 4.6 Normalization rules

- `asset_type`:
  - `computer`, `computers`, `pc`, `pcs`, `workstation`, `workstations`,
    `desktop`, `desktops`, `laptop`, `laptops` become `computer`.
  - `printer`, `printers` become `printer`.
  - `server`, `servers`, `srv`, `srvr` become `server`.
  - Matching is case-insensitive and ignores surrounding whitespace.
  - An unrecognized value is a validation error and the row is quarantined.
- Text fields: trim leading and trailing whitespace, collapse runs of
  internal whitespace to one space, and turn an empty result into `null`.
  This applies to `manufacturer`, `model`, `serial_number`, `cpu`,
  `printer_type`, `toner_model`, `network_port`, `location`, `department`,
  and `assigned_to`.
- `asset_id`: trim. The duplicate key is `casefold()` so `pc1001` and
  `PC1001` collide.
- Dates: accept `%Y-%m-%d`, `%m/%d/%Y`, and `%d-%b-%Y`. Store `%Y-%m-%d`.
  Slash dates are read as month first, matching the legacy US convention,
  and counted in the report as `slash_dates`. An unparseable date becomes
  `null` and records `invalid_date`.
- IP addresses: validate with `ipaddress.IPv4Address`. Store the canonical
  string. An invalid value becomes `null` and records `invalid_ip`.
- Integers: accept a plain integer string. Reject booleans, floats, and
  units. A bad value becomes `null` and records `invalid_number`.
- `storage_gb`: computers read `Storage_GB` as an integer. Servers read
  `Storage_TB` as a number, multiply by 1024, and round to the nearest whole
  GB. Each server conversion is counted as `storage_converted`.
- `cpu_cores`: parse as an integer when the source supplies it. The provided
  files do not, so the value is `null`.
- Booleans: accept `yes`, `no`, `true`, `false`, `1`, `0`, `y`, `n`,
  case-insensitive. A bad value becomes `null` and records
  `invalid_boolean`.
- `status`: map `active`, `in use`, `in-use`, `deployed` to `active`; `in
  stock`, `in-stock`, `spare` to `in-stock`; `maintenance`, `repair` to
  `maintenance`; `retired`, `disposed` to `retired`. The default is
  `active`.
- `role`: see section 4.4.

### 4.7 Provenance

Every accepted record stores:

- `source_file`: the base name of the CSV it came from, for example
  `Computers.csv`.
- `source_line`: the original line number, where the header is line 1.
- `imported_at`: UTC ISO 8601, for example `2026-11-23T19:04:00Z`.

Provenance is not part of the duplicate-content comparison. Two identical
rows from different files are still duplicates.

### 4.8 Collision and duplicate policy

- Import order is the order the user selected the files, then row order
  within each file. The report states the order used.
- The first accepted record for a duplicate key wins.
- A later row with the same duplicate key is `duplicate_asset_id` and is
  quarantined.
- A later row whose normalized content matches an accepted record but has a
  different `asset_id` is `duplicate_record` and is quarantined.
- A row with a missing `asset_id` or an unrecognized `asset_type` is
  quarantined.
- Nothing is silently overwritten. Every quarantine is counted and written
  to `rejected_rows.csv`.

### 4.9 Validation and quarantine

Validation collects errors per row. It never raises on the first bad cell.

Required checks:

- `asset_id` is non-empty after trimming.
- `asset_type` is one of the three canonical values.
- Date fields are ISO or `null`.
- IP fields are valid IPv4 or `null`.
- Integer fields are integers or `null`, and non-negative where section 4.3
  says so.
- Boolean fields are booleans or `null`.
- `details` contains every key for the type. Missing keys are filled with
  `null` and counted as `missing_detail_key`.
- Extra detail keys and extra base keys are dropped and counted as
  `unexpected_field`.

Quarantine output `rejected_rows.csv`:

- Keeps the original source columns in their original order.
- Adds `_errors` (semicolon-separated codes), `_source_file`, and
  `_source_line`.
- Is written next to `inventory.json`.
- Is never merged back into the inventory automatically.

### 4.10 Worked example record

```json
"PC1001": {
  "asset_id": "PC1001",
  "asset_type": "computer",
  "hostname_or_name": "Dell OptiPlex 7090",
  "manufacturer": "Dell",
  "model": "OptiPlex 7090",
  "serial_number": "DL7090A123",
  "department": null,
  "location": "MATH101",
  "status": "active",
  "purchase_date": "2024-03-15",
  "warranty_end": null,
  "assigned_to": "John Smith",
  "details": {
    "os": "Windows 11",
    "cpu": "Intel i7-11700",
    "ram_gb": 16,
    "storage_gb": 512
  },
  "source_file": "Computers.csv",
  "source_line": 2,
  "imported_at": "2026-11-23T19:04:00Z"
}
```

## 5. Part 2: Data conversion utility

### 5.1 Primary store

The in-memory inventory is a small object with two structures:

```
Inventory
  assets: dict[str, dict]      key is asset_id, value is one record
  order: list[str]             asset_id values in import order
  meta: dict                   source files, import order, counts
```

The dictionary is the primary store. The list preserves import order and
gives the sorting and searching benchmarks a natural list to work on.

### 5.2 Why these structures

| Structure | Strength | Cost | Use in AssetVault |
|-----------|----------|------|-------------------|
| `dict[str, record]` | O(1) average lookup by `asset_id`, prevents accidental duplicate ids, maps directly to a JSON object | No inherent order, keys must be strings | Primary store |
| `list[record]` | Preserves order, natural for iteration, sorting, and search benchmarks | O(n) lookup by id, allows duplicate ids | Import order and benchmarks |
| `dict` plus `order` list | Both fast id lookup and stable order | Two structures must stay in sync | Chosen design |
| JSON file | Portable, human-readable, no database, easy to hand to a boss | Whole-file rewrite, no partial updates, no concurrent writers | Persistence |

The trade-off is deliberate: the dict answers "where is AST-0001" in
constant time, while the list answers "show me everything in import order"
and "sort these records" without extra work. Keeping both costs a little
memory and a save-time consistency check.

### 5.3 JSON file shape

```json
{
  "schema_version": 1,
  "generated_at": "2026-11-23T19:04:00Z",
  "meta": {
    "record_count": 15,
    "source_files": ["Computers.csv", "Printers.csv", "Servers.csv"],
    "import_order": ["Computers.csv", "Printers.csv", "Servers.csv"],
    "counts_by_type": {"computer": 5, "printer": 5, "server": 5}
  },
  "assets": {
    "PC1001": {"...": "one record per asset_id"}
  },
  "order": ["PC1001", "PC1002", "PR2001", "SV3001"]
}
```

Rules:

- `assets` keys must equal the `order` values as a set.
- `order` must contain no duplicates.
- A load with mismatched keys and order is a data error with a clear
  message, not a crash.
- `schema_version` starts at 1. A future change increments it.

### 5.4 Multi-file input and type detection

- The CLI accepts one or more paths: `python3 convert_app.py a.csv b.csv`.
- The GUI file dialog uses `askopenfilenames`.
- Asset type detection order:
  1. File name, case-insensitive: contains `computer`, `pc`, or
     `workstation` means computer; `printer` or `print` means printer;
     `server` or `srv` means server.
  2. Column signature:
     - `PrinterType` or `MonthlyPageCount` means printer.
     - `Rack` or `VirtualizationHost` or `WarrantyExpiration` means server.
     - `CPU` and `RAM_GB` and `Storage_GB` means computer.
  3. If neither works, the file is quarantined with `unknown_asset_type`
     and the report names the file.
- A file may contain a `Type` or `AssetType` column. When present, it wins
  over the file name for each row. This supports one mixed file.

### 5.5 Import report

The converter prints and returns a report with these counts:

```
files_read, rows_read, valid, skipped_blank, quarantined,
duplicate_asset_id, duplicate_record, missing_required,
unknown_asset_type, invalid_date, invalid_ip, invalid_number,
invalid_boolean, missing_detail_key, unexpected_field,
slash_dates, extra_cells
```

The GUI shows the same counts in a compact summary after an import.

### 5.6 Conversion flow

```
paths -> detect type -> read CSV rows
rows -> asset_core.build_record -> normalize and validate
records -> first-wins collision check -> accepted or quarantine
accepted -> Inventory.assets and Inventory.order
Inventory -> inventory_store.save_inventory -> inventory.json
quarantined -> rejected_rows.csv
report -> console and GUI status
```

## 6. Shared core: asset_core.py

`asset_core.py` is the only module that knows the schema. It exports:

- Constants: `BASE_FIELDS`, `ASSET_TYPES`, `STATUS_VALUES`,
  `TYPE_DETAIL_FIELDS`, `CANONICAL_STATUS`.
- `normalize_asset_type(value) -> str | None`
- `normalize_text(value) -> str | None`
- `normalize_asset_id(value) -> str | None`
- `normalize_status(value) -> str`
- `normalize_role(value) -> str | None`
- `parse_date(value, field_name, errors) -> str | None`
- `parse_ip(value, field_name, errors) -> str | None`
- `parse_int(value, field_name, errors) -> int | None`
- `parse_bool(value, field_name, errors) -> bool | None`
- `storage_tb_to_gb(value, errors) -> int | None`
- `build_record(source_row, asset_type, source_file, source_line,
  imported_at) -> tuple[dict, list[str]]`
- `validate_record(record) -> list[str]`
- `record_fingerprint(record) -> str` for duplicate-content checks.
- `ImportReport` dataclass with the counts from section 5.5.
- `merge_records(existing, new_records) -> tuple[list[dict], ImportReport]`
  applying the first-wins rule.

Rules:

- The module never imports tkinter and never writes files.
- Every normalization and validation rule in section 4 lives here.
- `build_record` maps every provided column per section 4.4, including
  `Manufacturer`, `Model`, `SerialNumber`, server `CPU`, server
  `Storage_TB`, printer `TonerModel`, and printer `NetworkPort`.
- `storage_tb_to_gb` multiplies a TB value by 1024, rounds to the nearest
  whole GB, and records `invalid_number` when the value is not numeric.
- `convert_app.py`, `gui_app.py`, and `benchmark_app.py` import it.
- A test asserts that the base key set and every type detail key set match
  sections 4.2 and 4.3 exactly.

## 7. Synthetic data generator: generate_test_data.py

### 7.1 CLI

```bash
python3 generate_test_data.py --preset all --seed 244
python3 generate_test_data.py --preset small --count 500
python3 generate_test_data.py --preset benchmark --count 5000
python3 generate_test_data.py --preset fixtures
```

- `--seed` defaults to 244 and makes the output deterministic.
- `--count` overrides the per-type row count.
- `--out` overrides the output root, default `data/generated`.
- The generator never writes into `provided.info/`.

### 7.2 Output tiers

| Preset | Output | Rows |
|--------|--------|------|
| `small` | `small/Computers.csv`, `small/Printers.csv`, `small/Servers.csv` | 500 each, 1500 total |
| `benchmark` | `benchmark/Computers.csv`, `benchmark/Printers.csv`, `benchmark/Servers.csv` | 5000 each, 15000 combined |
| `fixtures` | `fixtures/*.csv` | small dirty files with documented counts |
| `all` | all three tiers | as above |

### 7.3 Real headers

The generator writes the exact provided headers so the converter is tested
against the real legacy format:

- Computers: `AssetTag,Manufacturer,Model,SerialNumber,CPU,RAM_GB,Storage_GB,OperatingSystem,Location,AssignedTo,PurchaseDate`
- Printers: `AssetTag,Manufacturer,Model,SerialNumber,IPAddress,PrinterType,TonerModel,Location,NetworkPort,MonthlyPageCount`
- Servers: `AssetTag,Manufacturer,Model,SerialNumber,CPU,RAM_GB,Storage_TB,OperatingSystem,IPAddress,Rack,VirtualizationHost,WarrantyExpiration`

### 7.4 Value pools

- Manufacturers: Dell, HP, Lenovo, HPE, Brother, Canon, Epson.
- Computer models: OptiPlex, ThinkCentre, EliteDesk, ProDesk.
- Printer models: LaserJet, HL-L, imageCLASS, WorkForce.
- Server models: PowerEdge, ProLiant, ThinkSystem.
- Operating systems: Windows 11, Windows 10, Ubuntu Server 24.04,
  Red Hat Enterprise Linux, VMware ESXi, Windows Server 2022.
- Locations: room codes such as `MATH101`, `ENG202`, `LIB201`, `SCI110`,
  `IT205`, `ADMIN100`.
- Names: a fixed pool of first and last names.
- Dates: purchase dates and warranty dates spread over several years.
- IPs: `10.10.x.y` for printers and `192.168.x.y` for servers.

### 7.5 Dirty fixtures

Each fixture has a documented expected count in `tests/fixtures/README.md`.

1. `duplicate_id.csv`: two rows share one `AssetTag`.
2. `duplicate_content.csv`: two rows are identical except `AssetTag`.
3. `missing_required.csv`: one row has a blank `AssetTag`.
4. `bad_date.csv`: one row has `2024-13-40`.
5. `bad_ip.csv`: one printer row has `999.1.1.1`.
6. `unknown_type.csv`: a file that matches no type signature.
7. `mixed_type_casing.csv`: file name and `Type` values use plural and
   coded forms.
8. `empty.csv`: zero bytes.
9. `header_only.csv`: header with no data rows.
10. `unexpected_columns.csv`: extra column and one missing column.
11. `extra_cells.csv`: a row with more cells than the header.
12. `all_problems.csv`: several of the above in one file.

### 7.6 Determinism

The same seed and preset produce byte-identical CSV files. A test regenerates
the small preset in a temporary directory and asserts row counts, headers,
and the first asset tag.

## 8. Part 3: Inventory management GUI

### 8.1 Stack

- Python 3.13.
- Tkinter and ttk from the standard library.
- No third-party GUI toolkit.
- The GUI never owns schema rules. It calls `asset_core` and
  `inventory_store`.

### 8.2 Layout

- Window title: `AssetVault - IT Inventory Manager`.
- Toolbar: Open CSV(s), Load Inventory, Save Inventory, Add Asset, Edit
  Asset, Delete Asset, search entry, type filter, status filter.
- Statistics panel: total assets, counts and percentages by type and status,
  warranties expiring within 90 days, records missing a location, records
  missing an owner.
- Main area: ttk Treeview with vertical and horizontal scroll.
- Status bar: file path, record count, filtered count, unsaved indicator.
- Add and Edit open a modal form dialog.

### 8.3 Table

Columns:

```
asset_id, asset_type, hostname_or_name, department, location, status,
purchase_date, warranty_end, assigned_to, details_summary
```

- `details_summary` is a short type-aware string, for example
  `Windows 11, 16 GB RAM, 512 GB` for a computer.
- Row item id is the `asset_id`.
- Sorting by clicking a column header is allowed but optional.
- Selecting a row fills the form on Edit and Delete.

### 8.4 Search and filter

- Free-text search matches `asset_id`, `hostname_or_name`, `department`,
  `location`, `assigned_to`, and every value in `details`, case-insensitive.
- Type filter: All, Computer, Printer, Server.
- Status filter: All, Active, In-stock, Maintenance, Retired.
- Search and filters combine.
- Clearing the search restores the filter result.
- A filtered count is shown in the status bar.

### 8.5 Add, edit, and delete

- Add Asset asks for the type first, then shows the base fields plus the
  detail fields for that type.
- `asset_id` must be unique. A collision shows a message and keeps the
  dialog open.
- Required fields are `asset_id` and `asset_type`.
- Edit loads the selected record, including details, and validates on save.
- Delete asks for confirmation and removes the record from `assets` and
  `order`.
- No change is written to disk until Save Inventory.

### 8.6 Statistics

- Total assets.
- Count and percentage by type.
- Count and percentage by status.
- Warranties ending within 90 days of today.
- Assets with no location.
- Assets with no assigned owner.
- Counts update after every load, add, edit, delete, and import.

### 8.7 Dirty state and safe save

- Any add, edit, delete, or import marks the inventory dirty.
- The title shows `*` while dirty.
- Save Inventory clears the mark.
- Closing with unsaved changes asks Save, Discard, or Cancel.
- The GUI writes only to the path the user chooses. It never writes into
  `provided.info/`.

### 8.8 Empty and error states

- On first launch the table is empty and the app says how to open a CSV or
  load an inventory.
- A missing, empty, or malformed JSON file shows a message and leaves the
  current data untouched.
- A CSV with no recognizable type is reported and nothing is merged.
- A missing Tkinter module prints the `nix-shell` instruction from the entry
  point.

### 8.9 Manual checks

- The window opens and the empty state is readable.
- Loading `data/inventory.json` shows 15 records from the provided files.
- Search for a location and a detail value both work.
- Type and status filters combine with search.
- Add, edit, and delete update the table and the statistics.
- The dirty marker appears and Save clears it.
- Closing with unsaved changes prompts.
- The provided inputs are unchanged after a save.

## 9. Part 4: Search and sort benchmark

### 9.1 Search algorithms

| Method | Structure | Expected cost | Purpose |
|--------|-----------|---------------|---------|
| Linear search by `asset_id` | list | O(n) | Baseline |
| Binary search by `asset_id` | list sorted once by id | O(log n) | Shows the value of sorting first |
| Dictionary lookup by `asset_id` | dict | O(1) average | Shows why the primary store is a dict |
| Linear search by `location` or `department` | list | O(n) | Realistic non-id search |

Each search reports the target used, whether it was found, and the elapsed
time.

### 9.2 Sort algorithms

| Algorithm | Expected cost | Note |
|-----------|---------------|------|
| Bubble sort | O(n^2) | Teaching baseline, very slow at 5000 |
| Insertion sort | O(n^2) average | Fast on nearly sorted data |
| Merge sort | O(n log n) | Stable |
| Quick sort | O(n log n) average, O(n^2) worst | Median-of-three pivot |
| Timsort (`sorted`) | O(n log n) | Python built-in baseline |

Sort keys:

- `asset_id`: string.
- `ram_gb`: integer, missing values sort as `-1`.
- `purchase_date`: ISO string, missing values sort as `""`.

### 9.3 Sizes and trials

- Sizes: 100, 500, 1000, 2500, 5000 records.
- Records are sampled without replacement from the loaded inventory. If the
  inventory is smaller than a size, use all records and note it.
- Trials: 5 per algorithm per size. Report mean and median.
- A warm-up run is allowed and is not counted.

### 9.4 Measurement

- Use `time.perf_counter()` around only the algorithm call.
- Copy the input before each sort trial so every run starts from the same
  data.
- Do not time file loading, data preparation, or printing.
- Record the Python version and record count in the output header.

### 9.5 Outputs

- A clean console table per size and algorithm.
- `benchmark_results.csv` with columns: `kind`, `algorithm`, `size`,
  `key`, `trial`, `seconds`, `found`.
- `benchmark_results.json` with the same data plus metadata.
- Optional `benchmark_search.png` and `benchmark_sort.png` when matplotlib is
  available. If it is not, print one line and continue.
- Charts use runtime on the y axis and record count on the x axis.

### 9.6 Analysis

The write-up answers:

- Why does dict lookup beat linear search by a wide margin?
- Why does binary search need a sorted list, and what does that sorting cost?
- At what size does bubble sort become impractical?
- How does Timsort compare with the hand-written sorts?
- How do measured times compare with the expected complexity?
- Why do timings vary between trials, and why report a median?

## 10. System architecture

### 10.1 Modules

| Module | Responsibility |
|--------|----------------|
| `asset_core.py` | schema, normalization, validation, provenance, collisions |
| `inventory_store.py` | JSON load and save, dict plus order list |
| `convert_app.py` | multi-file CSV to JSON converter and report |
| `gui_app.py` | Tkinter view and controller, no schema rules |
| `benchmark_app.py` | search and sort harness, timing, CSV/JSON/PNG output |
| `generate_test_data.py` | deterministic synthetic CSV generator |
| `park.jones.assetvault.py` | thin GUI entry point |
| `tests/` | pytest suite and fixtures |

### 10.2 Data flow

```
legacy CSV files -> convert_app -> asset_core -> Inventory
Inventory -> inventory_store.save_inventory -> inventory.json
inventory.json -> inventory_store.load_inventory -> Inventory
Inventory -> gui_app table, search, stats, edit, save
inventory.json -> benchmark_app -> results CSV, JSON, optional PNG
```

### 10.3 Dependencies

- Standard library: `csv`, `json`, `re`, `datetime`, `ipaddress`,
  `pathlib`, `dataclasses`, `argparse`, `random`, `time`, `statistics`,
  `tkinter`.
- Optional: `matplotlib` for charts only.
- Development: `pytest` through `shell.nix`.
- No database, no web server, no network calls.

## 11. Verification and validation

### 11.1 Provided fixture contract

- `Computers.csv`: 5 rows, 11 columns.
- `Printers.csv`: 5 rows, 10 columns.
- `Servers.csv`: 5 rows, 12 columns.
- Converted together: 15 accepted records, 0 quarantined, 3 types with 5
  each.
- Every record has the exact base keys and the exact detail keys for its
  type.
- No file under `provided.info/` changes.

### 11.2 Generated data contract

- Small preset: 500 rows per type, 1500 total.
- Benchmark preset: 5000 rows per type, 15000 combined.
- Every generated CSV uses the provided header for its type.
- The same seed produces the same output.
- Dirty fixtures produce the exact quarantine counts documented in
  `tests/fixtures/README.md`.

### 11.3 Unit tests

- `test_asset_core.py`: every normalization and validation rule, both a
  positive and a negative case; detail key sets; collision rules.
- `test_inventory_store.py`: JSON round-trip, order consistency, load errors.
- `test_convert_app.py`: multi-file merge, type detection, quarantine,
  provided input safety.
- `test_generate_test_data.py`: row counts, headers, determinism.
- `test_benchmark_app.py`: every algorithm returns the same order on small
  lists; search finds known and missing targets.
- `test_fixtures.py`: exact counts for the dirty fixtures.

### 11.4 Manual checks

- The GUI opens, loads, searches, filters, adds, edits, deletes, and saves.
- The statistics update after each change.
- The dirty marker and close prompt work.
- The saved JSON reloads with the same records and order.
- The provided files are byte-identical before and after a full run.

### 11.5 Benchmark checks

- Every sort returns a correctly ordered list.
- Every search finds a known target and reports a missing target as not
  found.
- Results files are written and parse as valid CSV and JSON.
- Charts are written when matplotlib is present and skipped cleanly when it
  is not.

## 12. Risks and limitations

- All provided columns are preserved. See section 4.5.
- `hostname_or_name` is a display name, not a real hostname, because the
  provided files have no hostname column.
- `department`, `status`, and some purchase and warranty dates are not in the
  provided files. `status` defaults to `active`; the others stay `null`.
- `cpu_cores` cannot be derived from the provided CPU strings, so it is
  `null` for now. The full CPU string is preserved in `details.cpu`.
- Server storage is converted from TB to GB. The provided whole-number TB
  values convert without loss; a fractional TB value is rounded to the
  nearest GB and counted.
- Slash dates are read as month first. A day-first legacy file would need a
  schema decision.
- JSON is rewritten as a whole file. Very large inventories are still small
  enough for this assignment.
- Tkinter has no drag-and-drop and a modest default look.
- Benchmark timings are noisy. The report uses several trials and a median.
- Matplotlib is optional, so charts are not guaranteed on every machine.
- The project deliberately uses no database, per the assignment.

## 13. Deliverables and file layout

```
wk13/
  asset_core.py
  inventory_store.py
  convert_app.py
  gui_app.py
  benchmark_app.py
  generate_test_data.py
  park.jones.assetvault.py
  tests/
  data/
    generated/
    inventory.json
    rejected_rows.csv
  docs/
    devnotes/park.jones.assetvault.psd.md
    deliverables/
      park.jones.assetvaultwk13.md
      park.jones.assetvaultwk13.pdf
      testfiles/
  ai.log/
    stg1.md
    stg2.md
  provided.info/          read-only
  results.md
  README.md
```

Deliverable write-up skeleton: see STANDARDS.md section 8.

## 14. Prompt logging standard

- One file per stage: `ai.log/stg1.md`, `ai.log/stg2.md`, and so on.
- Each file starts with the stage number, name, version, date, model,
  purpose, allowed files, and done-when check.
- Every user prompt is copied word for word.
- Every response gets a short, accurate `## AI Output` summary.
- No fabricated prompts, replies, or command output.
- Append only. Do not rewrite earlier entries.
- Full format: STANDARDS.md section 5.

## 15. Documented decisions

Decisions already locked with Jar:

1. Project name AssetVault, deliverable basename
   `park.jones.assetvaultwk13`.
2. Full schema: every provided column is preserved. Base fields include
   `manufacturer`, `model`, and `serial_number`. Detail keys are exactly
   those in sections 4.3.1 to 4.3.3.
3. Duplicate `asset_id`: first wins, later rows quarantined.
4. Primary store: dict keyed by `asset_id` plus an order list.
5. Multi-file input in one conversion run.
6. Test data: 500 rows per type plus 5000 rows per type for benchmarks,
   deterministic seed.
7. Benchmark output: CSV and JSON always, PNG optional.
8. Prompt logs in `ai.log/stgN.md`.

Resolved mapping decisions:

- `Manufacturer`, `Model`, and `SerialNumber` are base fields for every type.
- Server `CPU` is preserved in `details.cpu`.
- Server `Storage_TB` is converted to `details.storage_gb` in GB.
- Printer `TonerModel` and `NetworkPort` are preserved in details.
- Printer `PrinterType` is preserved in details and also drives `is_color`.
- `hostname_or_name` is `manufacturer` and `model` joined with one space,
  falling back to `model`, then `asset_id`.

No open schema change requests. The full schema in section 4 is approved and
`asset_core.py` implements it exactly.
