<!-- AIREADTHIS.md - AssetVault (CIT 244 wk13) -->
<!-- version: 0.1 -->

<!--
MODEL INSTRUCTION
This is the per-prompt checklist distilled from STANDARDS.md.
BUILD ROLE: run through this list before and after every code change.
DELIVER ROLE: the prompt log proves this checklist was followed.
-->

For every prompt you must:

- read `STANDARDS.md` first; it is the authority for this repo, along with
  the global AGENTS.md commit rules
- read `buildplan.md` and confirm which stage you are in
- read `docs/devnotes/park.jones.assetvault.psd.md` for the exact rule being
  implemented
- never edit `provided.info/`; it is read-only input
- keep every schema, normalization, validation, provenance, and collision
  rule in `asset_core.py`; the converter, GUI, and benchmark app import it
  and do not fork it
- make a version number in every file you create or substantially edit, and
  bump versions per STANDARDS.md section 4
- no em dashes anywhere: use commas, colons, or parentheses
- check variable and function names are readable and descriptive, and that
  code stays modular
- keep the header docstring current: Jar's name, what the module does, how
  to use it
- keep the `BUILD ROLE` and `DELIVER ROLE` comments accurate
- comment notable things: constants, thresholds, CSV edge cases, and
  branching decisions
- collect validation errors into an import report instead of crashing on a
  bad row; quarantine bad rows to `rejected_rows.csv`
- record `source_file` and `imported_at` on every accepted record
- apply the first-wins rule for duplicate `asset_id` values and count every
  duplicate, skip, and quarantine
- run `python3 -m pytest -v` and log every run in `./results.md` in the
  format from STANDARDS.md section 6, including FAILED tests and their fixes
- draft candidate text for the Thoughts (Jar) section into the `[AI INPUT]`
  placeholders in `results.md`; Jar edits or replaces them
- state limitations or things to consider
- append the exact prompt and a short, accurate response summary to the
  current stage file in `ai.log/stgN.md`, following STANDARDS.md section 5.
  Never fabricate an AI reply or command output.
- final deliverables go to `./docs/deliverables/` as
  `park.jones.assetvaultwk13.md` plus the same-named `.pdf`, following the
  skeleton in STANDARDS.md section 8
- test files go to `./docs/deliverables/testfiles/`
- never commit unless explicitly asked

Prompt log format (see STANDARDS.md section 5 for the full stage header):

```md
## Prompt N

Jar's exact words, copied without editing

## AI Output

short accurate summary of what the model did and what it did not do
---------------------------------
```
