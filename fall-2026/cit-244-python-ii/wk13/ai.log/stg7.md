# Stage 7: full test suite and fixtures

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Freeze the dirty fixtures under `tests/fixtures/`, add exact-count
  and safety tests, and run the full suite green.
- Files allowed: `tests/`, `tests/fixtures/README.md`, `results.md`.
- Done when: `python3 -m pytest -v` is green and every fixture count is
  asserted, not eyeballed.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2.

## AI Output

Regenerated the fixtures tier (to pick up the all_problems fix) and copied
the twelve CSV files to `tests/fixtures/` as a committed snapshot. Wrote
`tests/fixtures/README.md` documenting each expected count and
`tests/test_fixtures.py` with 17 exact-count and safety tests, including one
that snapshots the provided files and proves they are unchanged after a
conversion. Ran the full suite: 153 passed. Logged the real output in
`results.md`.

Command output (real):

```text
============================= 153 passed in 0.15s ==============================
```

---------------------------------
