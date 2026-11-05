<!-- AIREADTHIS.md - CleanDesk (CIT 244 wk10) -->
<!-- version: 1.1 -->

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
- read `docjar/park.jones.psd.md` for the exact rule being implemented
- never edit `assignmentbin/` or `data/employee_data_raw.csv`; they are
  read-only inputs
- make a version number in every file you create or substantially edit, and
  bump versions per STANDARDS.md section 4
- no em dashes anywhere: use commas, colons, or parentheses
- check variable and function names are readable and descriptive, and that
  code stays modular
- keep the header docstring current: Jar's name, what the module does, how
  to use it
- keep the `BUILD ROLE` and `DELIVER ROLE` comments accurate
- comment notable things: constants, thresholds, CSV edge cases, branching
  decisions
- Force Clean must count every inferred or placeholder value in
  `ForceCleanReport`, send unresolvable identity rows to failed records, and
  never overwrite the raw input
- run `python3 -m pytest -v` and log every run in `./results.md` in the
  table format from STANDARDS.md section 5, including FAILED tests and their
  fixes
- draft candidate text for the Thoughts (Jar) section into the `[AI INPUT]`
  placeholders in `results.md`; Jar edits or replaces them
- state limitations or things to consider
- update `docjar/prompts.md` with the exact prompt and a short, accurate
  summary of the response. Never fabricate an AI reply.
- final deliverables go to `./docjar/notebin/wk10/` as
  `park.jones.cleandeskwk10.md` plus the same-named `.pdf`, following the
  skeleton in STANDARDS.md section 7
- test files go to `./docjar/notebin/wk10/testfiles/`
- never commit unless explicitly asked

Prompt log format:

```md
##prompt:
words Jar actually typed
##AIOUTPUT
short accurate summary of what the model did and what it did not do
---------------------------------
```
