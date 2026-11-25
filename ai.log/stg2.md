# Stage 2: shared core

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Build `asset_core.py` so the unified schema, normalization,
  validation, provenance, and collision rules live in one module, and prove
  it with `tests/test_asset_core.py`.
- Files allowed: `asset_core.py`, `tests/test_asset_core.py`.
- Done when: `python3 -m pytest tests/test_asset_core.py -v` passes, and
  `Computers.csv`, `Printers.csv`, and `Servers.csv` each map to records
  with the exact keys from the psd.

## Prompt 1

```text
Read this dir and present a stage based plan.
```

## AI Output

Read the full wk13 tree, the authority docs (`STANDARDS.md`,
`AIREADTHIS.md`, `AGENTS.md`, `buildplan.md`), the psd, the professor
prompt, the stage 1 log, `README.md`, `results.md`, `requirements.txt`,
`shell.nix`, `.gitignore`, and the three provided CSVs. Confirmed stage 1
is done and stages 2-8 are not started. Presented a stage-based plan with
open decisions, then stopped for approval.

---------------------------------

## Prompt 2

```text
On the open decisions:

Fixture location - fine as a default, it's the only reading that works given data/generated is gitignored and tests/fixtures needs to exist for pytest.
Benchmark data - not really optional. psd 9.3 says sizes up to 5000 get sampled from the loaded inventory, and if that's the 15-record file, every size above 15 just falls back to "use all records and note it," so the benchmark becomes a no-op. Building benchmark/inventory.json first is required. I'd just do it instead of asking.
PDF export - real gap, shell.nix has nothing pinned. STANDARDS 8 already says the professor expects a CherryTree-exported PDF, so simplest answer is export manually from CherryTree rather than adding a tool to shell.nix.
Version cadence - no rule forces one bump per stage, reasonable default, genuinely your call.
Screenshot folder - already settled by .gitignore:32, barely worth asking.

One thing the plan didn't flag: results.md and ai.log/stg1.md both say no fake runs. Stage 2's done-when is a real pytest invocation, so make sure the actual output gets pasted in, not summarized as passing. 

approved
```

## AI Output

Ran the pre-step environment check (`nix-shell`): tkinter 8.6, pytest
9.0.3, matplotlib 3.10.9. Confirmed the three provided CSVs have 5 data
rows each (11, 10, and 12 columns).

Wrote `asset_core.py` (version 0.2) with the schema constants, the
normalization and parse helpers, `build_record`, `validate_record`,
`record_fingerprint`, the `ImportReport` dataclass, and `merge_records`.
Wrote `tests/test_asset_core.py` (version 0.2) with 93 tests. The first run
had one failure: `test_provided_servers_storage_converted` asserted every
server row converts to 4096 GB, but the rows use Storage_TB values of 4, 8,
12, 16, and 4. Fixed the test to assert `round(float(Storage_TB) * 1024)`
per row. The second run passed 93/93. Logged the real output in
`results.md`.

Command output (final, real):

```text
============================= 93 passed in 0.03s ==============================
```

The full output is pasted in `results.md` under the v0.2 run.

---------------------------------
