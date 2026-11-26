# STANDARDS.md - AssetVault (CIT 244 wk13)

<!-- version: 0.2 -->

<!--
MODEL INSTRUCTION
Read this file before every prompt. It is the authority for layout, naming,
code behavior, versioning, prompt logging, test logging, commits, and
deliverables.
BUILD ROLE: use sections 1-4 and 9 while writing code.
DELIVER ROLE: sections 5-8 define what must be logged and handed to the
professor. Cite this file when a decision is questioned.
-->

This is the core authority doc for this repo. Every AI session and every
human edit follows it. The assignment goal lives in
`provided.info/prompt.professor.md` and the concrete product contract lives
in `docs/devnotes/park.jones.assetvault.psd.md`.

Micro rules:
- No em dashes. Use commas, colons, or parentheses.
- Every file created or substantially edited carries a version comment.
- No commits unless explicitly asked.
- Never modify `provided.info/`.
- AssetVault reads legacy CSVs and writes new files. It never overwrites a
  provided input.
- The inventory is a JSON file, not a database.

## 1. Repo layout

```
wk13/                     project root
  provided.info/          professor inputs, read-only
    prompt.professor.md
    inventory.provided/   Computers.csv, Printers.csv, Servers.csv
  ai.log/                 one word-for-word prompt log per stage
    stg1.md, stg2.md, ...
  docs/
    devnotes/             psd and design notes
      park.jones.assetvault.psd.md
    deliverables/         final write-up, PDF, test files
      park.jones.assetvaultwk13.md
      park.jones.assetvaultwk13.pdf
      testfiles/
  data/                   generated inputs and working outputs, gitignored
    generated/
      small/              500 rows per asset type
      benchmark/          5000 rows per asset type
      fixtures/           small dirty and edge-case CSVs
    inventory.json
    rejected_rows.csv
  asset_core.py           shared schema, normalization, validation, provenance
  inventory_store.py      JSON load and save, dict plus order list
  convert_app.py          multi-file CSV to JSON converter and report
  gui_app.py              Tkinter inventory manager
  benchmark_app.py        search and sort benchmark harness
  generate_test_data.py   deterministic synthetic CSV generator
  park.jones.assetvault.py  thin GUI entry point
  tests/                  pytest suite and fixtures
  AGENTS.md               repo map and file ownership
  AIREADTHIS.md           per-prompt checklist
  STANDARDS.md            this file
  buildplan.md            stage order and done-when checks
  dev-expectations.md     professor's requirement rule
  README.md               run commands, module map, version notes
  results.md              full life-cycle test log
  requirements.txt        dependency policy
  shell.nix               Python with tkinter, pytest, matplotlib
  .gitignore              caches and generated outputs
```

## 2. Naming

- Code: descriptive `snake_case` for variables and functions. Names say what
  the thing holds or does. Banned: single letters, senseless words, and
  `for i in cheese`. A loop over rows is `for row in rows`.
- Constants: `UPPER_SNAKE_CASE`, defined once, in the module that owns them.
  Other modules import them, never redeclare a copy.
- Modules: one responsibility per module. Layering is domain
  (`asset_core.py`), persistence (`inventory_store.py`), applications
  (`convert_app.py`, `gui_app.py`, `benchmark_app.py`), entry point
  (`park.jones.assetvault.py`). The view never owns schema rules and the
  domain never imports tkinter.
- GUI callbacks use `_on_<action>` names. Treeview rows use the `asset_id`
  as the item id.
- Files and deliverables use the `park.jones.` prefix where the professor
  expects a named document.
- Schema keys are fixed by the psd. Code must use the exact keys
  `asset_id`, `asset_type`, `hostname_or_name`, `department`, `location`,
  `status`, `purchase_date`, `warranty_end`, `assigned_to`, and `details`.

## 3. Code standards

- Header docstring in every `.py` file: Jar's name, what the module does, how
  to use it.
- Version comment on its own line near the top of every file, for example
  `# version: 0.1`. Bump it whenever the module's behavior changes.
- Type hints on every function signature.
- Notable code gets comments: constants, thresholds, branching decisions,
  and CSV edge cases. Names carry the rest.
- Every scaffold module also carries `BUILD ROLE` and `DELIVER ROLE`
  comment blocks. A model filling the module reads those blocks first.
- Modular and reusable: functions take parameters instead of reading
  globals, and are testable without the GUI running.
- Standard library first. Tkinter for the GUI, `csv` for CSV, `json` for
  JSON, `ipaddress` for IP checks, `datetime` for dates, `time.perf_counter`
  for timing. Matplotlib is optional and only for charts.
- Money uses `Decimal`, never floats.
- Errors surface as messages at the application boundary. A malformed CSV,
  an empty file, an unknown asset type, or an unexpected schema must not
  crash the app.
- Deprecated or dead code is deleted, not commented out.

### 3.1 Schema and validation contract

`asset_core.py` is the only place that defines the unified schema,
normalization, validation, provenance, and collision rules. The converter,
GUI, and benchmark app import it. They must not redeclare or fork these
rules.

- Base fields: `asset_id`, `asset_type`, `hostname_or_name`, `manufacturer`,
  `model`, `serial_number`, `department`, `location`, `status`,
  `purchase_date`, `warranty_end`, `assigned_to`.
- Type-specific fields live in a `details` dictionary:
  - computer: `os`, `cpu`, `ram_gb`, `storage_gb`
  - printer: `ip_address`, `printer_type`, `toner_model`, `network_port`,
    `is_color`, `is_networked`, `page_count`
  - server: `ip_address`, `os`, `cpu`, `cpu_cores`, `ram_gb`, `storage_gb`,
    `rack_unit`, `role`
- Every provided column maps to a base or detail key. Server `Storage_TB`
  converts to `details.storage_gb` in GB. No provided column is dropped.
- Required for a valid record: `asset_id` and a recognized `asset_type`.
  Every other field may be `null` when the source does not supply it.
- `asset_type` is normalized to one of `computer`, `printer`, `server`.
  Casing, plural forms, and common codes (`PC`, `SRV`) map to the canonical
  value.
- Text is trimmed. An empty string becomes `null`.
- Dates normalize to ISO `YYYY-MM-DD`. An unparseable date becomes `null`
  and records a validation error.
- IPv4 addresses are validated with `ipaddress`. An invalid address becomes
  `null` and records a validation error.
- Numeric fields parse to integers where the schema says integer. A bad
  value becomes `null` and records a validation error.
- Booleans parse from `yes`, `no`, `true`, `false`, `1`, and `0`.
- Status uses one vocabulary: `active`, `in-stock`, `maintenance`,
  `retired`. The source has no status column, so imported rows default to
  `active`.
- Every record carries `source_file` and `imported_at` (UTC ISO timestamp)
  so a messy legacy row can be traced.

### 3.2 Collision and duplicate policy

- The first record for an `asset_id` wins, in import order. Import order is
  file selection order, then row order.
- A later row with an existing `asset_id` is a `duplicate_asset_id`. It is
  quarantined to `rejected_rows.csv`, never silently overwritten.
- A later row whose normalized content matches an accepted record but has a
  different id is a `duplicate_record`. It is quarantined and counted.
- A row missing `asset_id` or with an unrecognized `asset_type` is
  quarantined.
- Every accepted, skipped, and quarantined row is counted in the import
  report.

### 3.3 Data safety

- `provided.info/` is read-only. The converter never writes there.
- The converter writes `inventory.json` and `rejected_rows.csv` to a chosen
  output directory, default `data/`.
- The GUI asks for confirmation before deleting a record and warns on close
  when there are unsaved changes.
- Generated test data lives under `data/generated/` and is not source.
- The inventory JSON is the single portable artifact handed to the boss.

### 3.4 Multi-file input

- The converter accepts one or more CSV paths from the command line and the
  GUI file dialog accepts a multi-selection.
- Asset type is detected from the file name first (`computer`, `printer`,
  `server` and their plural and coded forms), then from the column
  signature.
- An unknown file is quarantined with a clear reason, not guessed.
- Merge order is the order the user selected the files, then row order.
  The first-wins collision rule depends on this order, so the report states
  the order used.

## 4. Versioning

- Format `vX.Y(.Z)`: major = restructure, minor = new feature, patch = fix.
- A version bump is declared once in `results.md` and reflected in the
  touched files' version comments, `README.md`, and the next deliverable.
- Scaffold files start at `v0.1`.

## 5. Prompt logging (ai.log)

Every stage gets one file: `ai.log/stg1.md`, `ai.log/stg2.md`, and so on.
The file is chronological and append-only. It records Jar's prompts word for
word and an accurate summary of the model output. The model never fabricates
a prompt, a reply, or a command result.

Each stage file starts with:

```md
# Stage N: <stage name>

<!-- version: 0.1 -->

- Date: YYYY-MM-DD
- Model: <provider/model id>
- Purpose: <one or two sentences on what this stage must produce>
- Files allowed: <list from buildplan.md>
- Done when: <the buildplan check>
```

Each exchange then uses this shape:

```md
## Prompt N

<Jar's exact words, copied without editing>

## AI Output

Short, accurate summary of what the model did, what it did not do, and any
command output that was actually run. No invented results.
---------------------------------
```

Rules:
- One stage per file. Do not merge stages.
- Copy the prompt verbatim, including typos.
- A verbatim prompt may contain em dashes or other style that this repo
  forbids in its own prose. Do not edit Jar's text; the exemption applies
  only inside the quoted prompt.
- Record the real model id and the real date.
- Summarize the response; do not rewrite it as if it were better.
- If a prompt spans several messages, keep them in order.
- Screenshots and snippets are referenced by file name under
  `docs/deliverables/testfiles/` or the deliverable image folder.
- No em dashes.

## 6. results.md (full life-cycle log)

Format (newest run at the top):

- Header line: `# AssetVault Test Results Log`, then one status line:
  `Version: vX.Y | Latest run: date | Runner: command | N/N passed`.
- One `## vX.Y run - date (latest|archived, N/N passed)` section per
  version.
- Each run section: one short paragraph on what changed, then a test table
  (`Cat | Area | Representative tests | Result`).
- Failed tests get their own table: test/symptom | what went wrong | fix.
- A `## Thoughts (Jar)` section per version with `[AI INPUT]` placeholders.
  The AI drafts candidate thoughts; Jar edits or replaces them. The AI never
  fabricates a finished thought.
- Live-run snippets in fenced code blocks where relevant.

## 7. Commit standard

- Format: `<subject one word lowercase>: <deliverable> [+ <deliverable>]`.
  Example: `project: standards + agents + buildplan + scaffold`.
- One commit per finished stage, made before starting the next stage.
- No conventional-commit prefixes, no emojis, no AI attribution footers.
- Never commit unless explicitly asked; commit only the files changed.

## 8. Deliverables

- Core write-up: `docs/deliverables/park.jones.assetvaultwk13.md` plus the
  same-named `.pdf` next to it.
- Test files: generated CSVs, the working `inventory.json`, and
  `rejected_rows.csv` in `docs/deliverables/testfiles/`.
- Benchmark evidence: `benchmark_results.csv`, `benchmark_results.json`,
  and any charts in `docs/deliverables/testfiles/`.
- Also: the `.py` files with internal documentation, `results.md`,
  `README.md`, and `docs/devnotes/park.jones.assetvault.psd.md`.
- The professor records the session in CherryTree and wants the exported PDF
  node with Jar's name in the filename. The Markdown file is the source of
  record; the PDF is exported from CherryTree or from the Markdown.
- Deliverable skeleton:

```
1. Header block: course/week, student, project, versions covered, date,
   environment, model used
2. Table of contents
3. Overview (what this round delivered, test count movement)
4. Part 1: schema analysis and design (common fields, unified schema,
   source mapping, verification)
5. Part 2: data conversion utility (structures, trade-offs, validation,
   quarantine report)
6. Part 3: inventory management GUI (features, screenshots, manual checks)
7. Part 4: benchmark methodology, results tables, charts, analysis
8. Thoughts and prompt timeline (numbered subsections matching the parts)
9. Test results summary (table)
10. Limitations and reflection (what worked, limitations, model log,
    what I would do differently)
11. Appendix: pytest output, problems-and-fixes table, files-touched table
```

## 9. Test data standard

The app is exercised against the provided files, generated small files, and
generated benchmark files. Exact counts are asserted in pytest, not
eyeballed.

1. `provided.info/inventory.provided/Computers.csv`: 5 rows, 11 columns.
2. `provided.info/inventory.provided/Printers.csv`: 5 rows, 10 columns.
3. `provided.info/inventory.provided/Servers.csv`: 5 rows, 12 columns.
4. Generated small set: 500 rows per asset type under
   `data/generated/small/`.
5. Generated benchmark set: 5000 rows per asset type (15000 combined) under
   `data/generated/benchmark/`.
6. Dirty fixtures under `data/generated/fixtures/`: duplicate `asset_id`,
   duplicate content, missing required field, bad date, bad IP, unknown
   asset type, mixed casing and plural type names, empty file, header-only
   file, unexpected columns, and a row with extra cells.
7. `generate_test_data.py` is deterministic for a given `--seed`. A test
   regenerates a small set and asserts the same row count and headers.

The real counts are computed by a real run. Do not copy numbers into the
deliverable without a run.

## 10. Model handoff protocol

- One file per prompt. Paste the full file contents explicitly.
- Read `STANDARDS.md`, `buildplan.md`, the target module, and the relevant
  tests before writing a line.
- You run the command and paste the output back. Never invent command output.
- Append to the current `ai.log/stgN.md` after every exchange.
- Run `python3 -m pytest -v` after every change and log the real result in
  `results.md`.
- If a requirement is ambiguous, stop and ask Jar. Do not guess a rule that
  changes data.
