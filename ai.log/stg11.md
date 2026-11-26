# Stage 11: pre-submission cleanup

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Close three pre-submission gaps so the repo meets the assignment
  as written: delete stray generated outputs from read-only and working
  folders, regenerate the benchmark tier at 5000 entries per file so the
  sort and search tests run on files that meet the 5000-entry requirement,
  and refresh the deliverable copies, write-up, results log, and PDF.
- Files allowed: `generate_test_data.py`, `tests/test_generate_test_data.py`,
  `data/generated/benchmark/*`, `benchmark_results.*`,
  `docs/deliverables/*`, `docs/devnotes/park.jones.assetvault.psd.md`,
  `STANDARDS.md`, `buildplan.md`, `README.md`, `results.md`, `.gitignore`.
- Done when: the benchmark CSVs each hold 5000 rows, the full suite is
  green, and the write-up and PDF reflect the 15000-record inventory.

## Prompt 1

```text
with this prompt, does it meet reqs if i submitt? [professor assignment text]
```

## AI Output

Reviewed every part against the professor's text and reported which
requirements are met. Flagged three pre-submission gaps: a converter output
left inside `provided.info/`, the benchmark CSVs being 2000/1500/1500
instead of at least 5000 entries per file, and stray screenshot working
files. Offered a four-step cleanup plan.

## Prompt 2

```text
alright go
```

## AI Output

Ran all four steps. Deleted `provided.info/inventory.provided/inventory
total.json` and `data/inventory total.json`. Changed `generate_test_data.py`
so the benchmark preset writes 5000 rows per type (removed the 40/30/30
split helper), renamed the generator test to assert 5000 rows per file,
regenerated the tier, and rebuilt the 15000-record benchmark inventory. Re-
ran the benchmark (47.39s over 475 trials) and the charts. Refreshed the
deliverable testfiles and the write-up timing table with the fresh real
numbers. Updated `psd.md`, `STANDARDS.md`, `buildplan.md`, `README.md`,
`results.md`, and this log; deleted duplicate screenshot files; regenerated
the PDF. Full suite passes 164/164. No commit was made.

---------------------------------
