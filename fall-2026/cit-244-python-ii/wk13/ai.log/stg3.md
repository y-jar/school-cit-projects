# Stage 3: synthetic data generator

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Build `generate_test_data.py` so the small, benchmark, and
  fixture tiers are produced deterministically with the exact legacy
  headers, and prove it with `tests/test_generate_test_data.py`.
- Files allowed: `generate_test_data.py`, `tests/test_generate_test_data.py`.
- Done when: `python3 generate_test_data.py --preset all` produces the three
  tiers and `python3 -m pytest tests/test_generate_test_data.py -v` passes.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2.

## AI Output

Wrote `generate_test_data.py` (version 0.3) with the exact provided headers,
value pools, deterministic row builders, the small, benchmark, and fixture
tiers, and an argparse CLI. Wrote `tests/test_generate_test_data.py`
(version 0.3) with 11 tests. Ran the generator with `--preset all --seed 244`
and confirmed 500 rows per type (small), a 5000-row benchmark split of
2000/1500/1500, and twelve fixture files. Ran the full suite and pasted the
real output in `results.md`.

Command output (real):

```text
data/generated/small/Computers.csv
data/generated/small/Printers.csv
data/generated/small/Servers.csv
data/generated/benchmark/Computers.csv
data/generated/benchmark/Printers.csv
data/generated/benchmark/Servers.csv
data/generated/fixtures/duplicate_id.csv
data/generated/fixtures/duplicate_content.csv
data/generated/fixtures/missing_required.csv
data/generated/fixtures/bad_date.csv
data/generated/fixtures/bad_ip.csv
data/generated/fixtures/unknown_type.csv
data/generated/fixtures/mixed_type_casing.csv
data/generated/fixtures/empty.csv
data/generated/fixtures/header_only.csv
data/generated/fixtures/unexpected_columns.csv
data/generated/fixtures/extra_cells.csv
data/generated/fixtures/all_problems.csv
```

```text
============================= 104 passed in 0.09s ==============================
```

---------------------------------
