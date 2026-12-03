# Stage 8: packaging and deliverable

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Copy the generated data and benchmark results to
  `docs/deliverables/testfiles/`, write the deliverable Markdown, and
  finalize the README, results, and prompt log.
- Files allowed: `docs/deliverables/park.jones.assetvaultwk13.md`,
  `docs/deliverables/testfiles/`, `README.md`, `results.md`, `ai.log/`.
- Done when: the PDF exists, the test files exist, the inventory JSON
  exists, and the last `results.md` run is green.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2. Per that approval,
the PDF is exported manually from CherryTree, so no PDF tool was added to
`shell.nix` and no `.pdf` was produced here.

## AI Output

Copied the small, benchmark, and fixture CSVs, `inventory.json`,
`rejected_rows.csv`, the benchmark inventory, and the benchmark result
files to `docs/deliverables/testfiles/`. Kept the GUI screenshot in
`docs/deliverables/imgbin/gui_main.png`. Wrote the full deliverable
`docs/deliverables/park.jones.assetvaultwk13.md` citing `file:line` for the
schema, converter, GUI, and benchmark. Updated `README.md` with the final
run commands and complete status. Ran the full suite one last time: 153
passed. The `.pdf` is left for Jar to export from CherryTree, as decided.

Command output (real):

```text
============================= 153 passed in 0.14s ==============================
```

---------------------------------
