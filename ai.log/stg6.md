# Stage 6: search and sort benchmark

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Build `benchmark_app.py` and `tests/test_benchmark_app.py` so
  search and sort algorithms are measured against the inventory and the
  results are written to CSV, JSON, and optional PNG charts.
- Files allowed: `benchmark_app.py`, `tests/test_benchmark_app.py`.
- Done when: `python3 benchmark_app.py data/inventory.json` writes both
  result files, prints the tables, and `python3 -m pytest
  tests/test_benchmark_app.py -v` passes.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2. Per that approval,
`data/generated/benchmark/inventory.json` was built first so the 5000-record
sizes are real, not a no-op fallback.

## AI Output

Wrote `benchmark_app.py` (version 0.6) with three searches (linear,
binary, dict) plus a non-id linear search, and five sorts (bubble,
insertion, merge, quick, Timsort) over the asset_id, ram_gb, and
purchase_date keys. Added median-of-three quick sort (Lomuto partition), a
recursion-limit bump, a seeded shuffle so full-inventory sizes are not
pre-sorted, and CSV/JSON/PNG output. Fixed a JSON serialization error where
the summary used tuple keys, and rewrote quick sort after a correctness
failure. Wrote 8 correctness tests. Built the benchmark inventory (5000
records) and ran the harness: 47.83s over 475 trials. Full suite: 136
passed. Logged the real output in `results.md`.

Command output (real):

```text
wrote benchmark_results.csv and benchmark_results.json
wrote benchmark_results_search.png
wrote benchmark_results_sort.png
total benchmark time: 47.83s over 475 trials
```

```text
============================= 136 passed in 0.13s ==============================
```

---------------------------------
