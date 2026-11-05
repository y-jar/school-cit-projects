# prompts.md - CleanDesk wk10 conversation log

<!-- chronological: each prompt is what Jar said verbatim. AIOUTPUT is a
short, accurate summary of what the model did. Full details live in the
deliverable. Never write a reply that did not happen. -->

<!-- version: 1.2 -->

##prompt:
read this repo: /home/jar/kilnjar/vaults-jar/school/fall 2026/CIT 244: Python II/wk9

the goal is to mirror the planning and setup to get this to run.core parts; buildplan file, agent / standards files, + other files with comments inside stating waht the model should put in here and what the file will be used for in buildprocess and in deliver stage. 

in this repo take note of "my thoughts.md" as it contains my workings on the project.

##AIOUTPUT
Read the week 9 authority docs, psd, build plan, README, results log, prompt
log, and the week 10 professor prompt, `my thoughts.md`, and raw CSV. No
files changed in the read-only pass. Proposed a mirrored scaffold at the
week 10 root, a CleanDesk Tkinter app, a stdlib-only runtime, and a Nix shell
because the host Python has no `_tkinter`. Presented a stage list, a file
role table, and a verified raw-data audit. Asked for approval before edits.

---------------------------------

##prompt:
you can adjust the contents of the psd and build plan, but it is needed to be specific, ask me questions for things not covered. the goal for you is to add the files so another model will build and act under this repo.

##AIOUTPUT
Asked nine decision questions about project root, app name, save behavior,
required fields, duplicate policy, department normalization, outlier rule,
search scope, and test data. Recorded Jar's answers: root is `wk10`, name is
CleanDesk, save writes a cleaned copy only, the app must handle the ten
listed CSV edge cases, duplicates are flagged for per-row user choice,
department normalization uses a known map with ambiguous codes left flagged,
outliers use hard bounds only, search is issue filter plus free text plus a
duplicate view, and fixtures are AI-generated with known issue counts.
Started writing the scaffold files under the week 10 root.

---------------------------------

##prompt:
[Decision answers provided through the question UI: project root wk10; app
name CleanDesk; save a cleaned copy only; handle the ten listed CSV edge
cases; flag duplicates and let the user choose per row; known department map
with ambiguous codes left flagged; hard bounds only; issue filter plus free
text plus duplicate view; AI-generated fixtures with known counts.]

##AIOUTPUT
Wrote the week 10 scaffold at the `wk10` root: authority docs, psd, build
plan, results skeleton, README, deliverable skeleton, Nix shell, CSV loader,
issue model, Tkinter shell, entry point, and pytest files. Ran
`nix-shell --run 'python3 -m pytest -v'` and recorded 22 passed. Verified
Tkinter 8.6 and module imports under `shell.nix`. A raw-file diagnostic
reported 381 missing values, 14 duplicate rows, and 170 uncleanable rows.
A full GUI launch was not run in the headless session.

---------------------------------

##prompt:
alright ran a test, it functions. lets keep at the next stage. go!

##AIOUTPUT
Implemented buildplan stage 2 and the safe auto-fix path from stage 3. Added
email, date, phone, salary, age, performance, department, whitespace, and
state rules to `cleaning_rules.py`, with auto-fix suggestions only where
the psd allows them. Added 23 rule tests, bringing the suite to 45. Ran
`nix-shell --run 'python3 -m pytest -v'`: 45 passed. Raw-file diagnostic:
825 issues before fixes, 373 safe fixes applied, 452 issues remaining
(381 missing values, 41 out-of-range ages, 16 ambiguous dates, 14 duplicate
rows). Updated results.md, README.md, AGENTS.md, buildplan.md, and the
fixture contract to record v0.2 progress.

---------------------------------

##prompt:
alright i tested, looks good sofar. you may proceed.

##AIOUTPUT
Proceeded with buildplan stage 9. Created the ten fixture CSVs in
`tests/fixtures/`: clean, one duplicate, blank rows, missing values, invalid
emails, inconsistent dates, mixed salary, all problems, schema mismatch, and
empty. Added `tests/test_fixtures.py` with 12 exact-count tests, including
the raw baseline and the auto-fix result. Ran
`nix-shell --run 'python3 -m pytest -v'`: 57 passed. Updated results.md,
README.md, AGENTS.md, buildplan.md, and the fixture contract to v0.3.
GUI screenshots and the final cleaned CSV still need a desktop session.

---------------------------------
