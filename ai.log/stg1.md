# Stage 1: scaffold docs and psd

<!-- version: 0.2 -->

- Date: 2026-11-23
- Model: opencode / deepseek-v4.1-flash-free
- Purpose: Copy the wk10 workflow, strip the CleanDesk and employee data,
  adapt it to AssetVault, and write the product specification for all four
  assignment parts.
- Files allowed: `AGENTS.md`, `STANDARDS.md`, `AIREADTHIS.md`,
  `buildplan.md`, `dev-expectations.md`, `README.md`, `results.md`,
  `requirements.txt`, `shell.nix`, `.gitignore`,
  `docs/devnotes/park.jones.assetvault.psd.md`, `ai.log/stg1.md`.
- Done when: every file above exists, the psd has no placeholders, and Jar
  has reviewed the schema mapping and the open decisions.

## Prompt 1

```text
# Work Plan: Project Setup and PSD Drafting

## Phase 1: Workspace Discovery and Workflow Adaptation
1. Inspect current directory and `../wk10`: Check existing files, folder layout, and workflow conventions in `../wk10`.
2. Copy agent and standards files: Bring over relevant files such as `AGENTS.md`, coding standards, and workflow templates into the new workspace.
3. Adapt the workflow: Strip out `wk10`-specific data, paths, and references while keeping the core AI collaboration rules intact.
4. Establish prompt logging standard: Define a rule requiring verbatim logging of every user prompt into stage-specific files (`stg1.md`, `stg2.md`, etc.), each starting with a stage description and purpose.

## Phase 2: PSD Finalization
1. Lock in architecture and data model: Confirm shared core modules (`asset_core.py`), input formats, collision handling, and primary/secondary data structures.
2. Define subsystem scope: Finalize requirements across data conversion and quarantine, synthetic data generation (`generate_test_data.py`), GUI features, and search/sort benchmarking.
3. Resolve open questions: Clarify ambiguous details below before writing implementation code.

---

# Product Specification Document (PSD) Draft

## 1. Overview and Shared Architecture
* Shared Core (`asset_core.py`): Centralizes shared schemas, normalization helpers, validation rules, and provenance tracking so modules do not duplicate logic.
* Prompt Logging Standard: Every user prompt is recorded word-for-word in stage files (`stg1.md`, `stg2.md`, etc.), with each file opening with a clear description of the stage and its purpose.
* Synthetic Data Generator (`generate_test_data.py`): Generates CSV test datasets, including messy or edge-case rows and large volumes (`5,000+` records), for import, UI, and benchmark testing.
* Multi-File Input Support: Supports ingesting multiple input files across asset types and formats.

## 2. Data Model, Normalization, and Provenance
### Core + Type-Specific Extension Model
Every record shares a common base set of fields plus a `details` (or `attributes`) dictionary for type-specific properties:

* Base Fields: `asset_id`, `asset_type`, `hostname_or_name`, `department`, `location`, `status`, `purchase_date`, `warranty_end`, `assigned_to`
* Computers (`details`): `os`, `cpu`, `ram_gb`, `storage_gb`, `serial_number`
* Printers (`details`): `ip_address`, `model`, `is_color`, `is_networked`, `page_count`
* Servers (`details`): `ip_address`, `os`, `rack_unit`, `cpu_cores`, `ram_gb`, `role`

### Normalization and Provenance
* Type Standardization: Normalize `asset_type` values (for example, mapping variants like `Printers` or `SRV` to canonical `computer`, `printer`, `server`) regardless of casing or pluralization.
* Provenance Tracking: Attach `source_file` and `imported_at` metadata to each record to trace origins of legacy or malformed rows.
* Duplicate / Collision Policy: Flag duplicate `asset_id` collisions during import rather than silently overwriting existing records.

## 3. Data Conversion Utility and Validation
### Data Structures to Compare and Document
* Primary Store (`dict` by `asset_id`): Maps IDs to records (`{"AST-0001": {...}}`) for O(1) ID lookup, duplicate detection, and clean JSON serialization.
* Secondary Collection (`list`): Preserves import ordering, supports bulk iteration, and serves as input for list-based sorting and search benchmarks.
* Trade-off Documentation: Explicitly document when to use `dict` (fast ID lookup, collision checks, JSON export) versus `list` (ordering, iteration, sorting algorithms).

### Validation and Quarantine Reporting
* Non-Fatal Import: Avoid crashing on single bad rows; collect errors and warnings into an import summary (valid count, quarantined count, missing required fields, malformed dates or IP addresses).
* Quarantine Log: Optionally export invalid or flagged rows to `rejected_rows.csv` with error reasons.

## 4. Inventory Management GUI
* Framework Choice: `tkinter` / `ttk` (zero external dependencies, standard library, `Treeview` table, search/filter controls, Add/Edit forms) or `CustomTkinter` / `PySide6` for richer styling.
* Live Search and Filtering: Search across `asset_id`, hostname/name, department, location, or `assigned_to`, paired with quick filters for `All`, `Computer`, `Printer`, and `Server`.
* Statistics Panel: Display total asset count, counts and percentages by type/status, and alerts (such as upcoming warranty expirations or missing location/owner).
* Safe Save and Dirty State: Indicate unsaved edits (for example, `*` in title/status) and export in the dictionary-keyed JSON structure.

## 5. Search and Sort Benchmarking
### Search Algorithms
* Linear Search (`list`): O(n) baseline for non-ID attributes (such as `department` or `model`).
* Binary Search (sorted `list` by `asset_id`): O(log n) lookup demonstrating the upfront cost and payoff of sorting.
* Hash / Dictionary Lookup (`dict` by `asset_id`): O(1) average lookup for exact ID queries.

### Sorting Algorithms and Scales
* Algorithms: Custom implementations (such as Bubble Sort, Insertion Sort, Merge Sort, Quick Sort) benchmarked against Python's built-in `sorted()` / `.sort()` (Timsort).
* Dataset Sizes and Keys: Test across `100`, `500`, `1,000`, `2,500`, and `5,000+` records, comparing string keys (`asset_id`) against numeric or date keys (`ram_gb`, `page_count`, dates).

### Measurement and Reporting
* Use `time.perf_counter()` across multiple trials per dataset size (averaging or taking medians to reduce OS jitter).
* Output formatted console tables and save results to CSV/JSON and/or `matplotlib` charts comparing runtime against record count.

---

# Clarifications Needed

1. Multi-file input formats: Beyond CSV, should the importer also support JSON, Excel (`.xlsx`), or TSV files?
2. Duplicate collision handling: When a duplicate `asset_id` is flagged, should the first occurrence be kept and later ones quarantined, or should all colliding records be flagged for manual review?
3. GUI framework preference: Do you prefer sticking with built-in `tkinter` / `ttk` for zero-dependency reliability, or using an external library like `CustomTkinter` or `PySide6`?
4. Deliverable format: Do you want this saved as a Markdown file (such as `PSD.md` and `WORK_PLAN.md`) in the workspace once we inspect `../wk10`?
```

## AI Output

Read the wk13 tree and the wk10 workflow (`AGENTS.md`, `STANDARDS.md`,
`AIREADTHIS.md`, `buildplan.md`, `dev-expectations.md`,
`docjar/park.jones.psd.md`), plus the three provided CSVs. Checked the
environment: host Python 3.13.17 has tkinter 8.6 and matplotlib 3.10.9 but
no pytest; `nix-shell` is present. Asked eight clarifying questions about
name, scope, doc layout, schema strictness, duplicate policy, benchmark
output, prompt-log location, and test data sizes.

After the answers, wrote the stage 1 files: `AGENTS.md`, `STANDARDS.md`,
`AIREADTHIS.md`, `buildplan.md`, `dev-expectations.md`, `shell.nix`,
`requirements.txt`, `.gitignore`, `README.md`, `results.md`,
`docs/devnotes/park.jones.assetvault.psd.md`, and this log. The psd covers
the unified schema, source mapping, normalization, provenance, collision
policy, dict plus order store, JSON shape, multi-file conversion, the
synthetic generator, the GUI, the benchmark, verification, and risks.

Did not write application code, tests, generated data, the deliverable PDF,
or any commit. Did not modify `provided.info/`.

---------------------------------

## Prompt 2

```text
alright go
```

## AI Output

Executed the approved plan one file per step. Created the twelve stage 1
files listed in the header. No application code, tests, generated data, PDF,
or commit were produced.

---------------------------------

## Prompt 3

```text
i want full description in the psd. so add it
```

## AI Output

Updated the psd to the full schema so no provided column is dropped. Added
`manufacturer`, `model`, and `serial_number` to the base fields. Computer
details now hold `os`, `cpu`, `ram_gb`, and `storage_gb`. Printer details
add `printer_type`, `toner_model`, and `network_port` and keep
`ip_address`, `is_color`, `is_networked`, and `page_count`. Server details
add `cpu` and `storage_gb` and keep `ip_address`, `os`, `cpu_cores`,
`ram_gb`, `rack_unit`, and `role`. Updated the source mapping, normalization
rules, validation notes, worked example, risks, and locked decisions.
Converted server `Storage_TB` to `storage_gb` in GB. Bumped the psd to 0.2
and aligned STANDARDS.md section 3.1 and buildplan.md stage 2. No application
code, tests, generated data, PDF, or commit were produced.

---------------------------------
