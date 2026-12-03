# STANDARDS.md - CleanDesk (CIT 244 wk10)

<!-- version: 1.1 -->

<!--
MODEL INSTRUCTION
Read this file before every prompt. It is the authority for layout, naming,
code behavior, versioning, test logging, commits, and deliverables.
BUILD ROLE: use sections 1-4 and 9 while writing code.
DELIVER ROLE: sections 5-8 define what must be logged and handed to the
professor. Cite this file when a decision is questioned.
-->

This is the core authority doc for this repo. Every AI session and every
human edit follows it. The assignment goal lives in
`docjar/promptfromprofessor.md` and the concrete product contract lives in
`docjar/park.jones.psd.md`.

Micro rules:
- No em dashes. Use commas, colons, or parentheses.
- Every file created or substantially edited carries a version comment.
- No commits unless explicitly asked.
- Never modify `assignmentbin/` or the original raw CSV.
- CleanDesk writes a cleaned copy and a failed-records file. It never
  overwrites the source file.

## 1. Repo layout

```
wk10/                     project root
  assignmentbin/          professor inputs, read-only
  workbin/                Jar's loose notes, not app output
  data/                   working copy of the raw CSV
  docjar/                 all documentation
    park.jones.psd.md     program development specification
    prompts.md            chronological prompt log
    promptfromprofessor.md
    notebin/wk10/         deliverable, test files, screenshots, cleaned data
      imgbin/             screenshots for the deliverable
      testfiles/          fixtures and test CSVs uploaded with the deliverable
  tests/                  pytest suite
    fixtures/             small CSVs with documented issue counts
  cleaning_rules.py       domain rules: detection, classification, auto-fix
  record_store.py         persistence: CSV load, schema check, CSV write
  gui_app.py              Tkinter view and controller
  park.jones.cleandesk.py entry point, name in filename
  results.md              full life-cycle test log
  README.md               run commands, module map, version notes
  shell.nix               Python, tkinter, pytest
  requirements.txt        dependency policy
  .gitignore              caches and generated outputs
```

## 2. Naming

- Code: descriptive `snake_case` for variables and functions. Names say what
  the thing holds or does. Banned: single letters, senseless words, and
  `for i in cheese`. A loop over rows is `for row in rows`.
- Constants: `UPPER_SNAKE_CASE`, defined once, in the module that owns them.
  Other modules import them, never redeclare a copy.
- Modules: one responsibility per module. Layering is domain
  (`cleaning_rules.py`), persistence (`record_store.py`), view and controller
  (`gui_app.py`), entry point (`park.jones.cleandesk.py`). The view never
  owns cleaning rules and the domain never imports tkinter.
- GUI callbacks use `_on_<action>` names. Treeview rows use the 0-based data
  index as the item id so an issue can select its row.
- Files and deliverables use the `park.jones.` prefix where the professor
  expects a named document.

## 3. Code standards

- Header docstring in every `.py` file: Jar's name, what the program does,
  how to use it.
- Version comment on its own line near the top of every file, for example
  `# version: 0.1`. Bump it whenever the module's behavior changes.
- Type hints on every function signature.
- Notable code gets comments: constants, thresholds, branching decisions,
  and CSV edge cases. Names carry the rest.
- Every scaffold module also carries `BUILD ROLE` and `DELIVER ROLE`
  comment blocks. A model filling the module reads those blocks first.
- Modular and reusable: functions take parameters instead of reading
  globals, and are testable without the GUI running.
- Money uses `Decimal`, never floats.
- Errors surface as messages at the GUI boundary. A malformed CSV, an empty
  file, or an unexpected schema must not crash the app.
- Deprecated or dead code is deleted, not commented out.

### 3.1 Generic CSV contract

CleanDesk is designed around employee data but must not crash when the file
is different.

- The app must load any comma-separated file with a header row.
- Known employee columns are optional. Rules for a missing column are
  skipped and reported once as a schema note.
- Unexpected columns are preserved, displayed, and reported once.
- Duplicate header names are disambiguated with `_2`, `_3`, and reported.
- Fully blank rows are skipped and counted.
- A file with more cells than headers records the extra cells and reports
  them. It must not corrupt the known columns.
- An empty or header-only file produces a clear message, not a traceback.
- The app never invents data. A blank stays blank until a rule or the user
  supplies a value.

### 3.2 Data safety

- The original raw CSV is read-only.
- `record_store.write_cleaned_copy()` must refuse to write to the original
  path.
- The default cleaned path is `<original>_cleaned.csv`.
- The failed-records file is `failed_records.csv` beside the cleaned file.
- The GUI asks for confirmation before removing a row from the working set.

### 3.3 Force Clean

Force Clean is the automatic path that resolves as much as it can from the
employee data patterns. It is employee-specific but must not crash on a
generic CSV.

- Infer missing names from emails and missing emails from names.
- Infer `first.last@company.com` and add a numeric suffix on collision.
- Fill missing phones with `(000) 000-0000` and count them.
- Fill missing or invalid dates with the median parsed date.
- Fill missing, invalid, or negative salaries with the median salary.
- Fill missing or invalid ages and performance scores with their medians.
- Clamp age to 18 to 100 and performance to 1 to 10.
- Canonicalize departments. Unknown or ambiguous values fall back to the
  most common department and the substitution is counted.
- Fill missing city and state with their modes.
- Remove exact duplicate rows, keeping the first.
- Reassign duplicate ids that have different data.
- Send rows with no usable name and no usable email to
  `failed_records.csv`.
- Every inference, fill, clamp, normalization, duplicate removal, and
  failed row is counted in `ForceCleanReport`.
- The CLI prints the report. The GUI shows a compact summary in the status
  bar.
- Force Clean writes new files. It never overwrites the raw input.

## 4. Versioning

- Format `vX.Y(.Z)`: major = restructure, minor = new feature, patch = fix.
- A version bump is declared once in `results.md` and reflected in the
  touched files' version comments, `README.md`, and the next deliverable.
- Scaffold files start at `v0.1`.

## 5. results.md (full life-cycle log)

Format (newest run at the top):

- Header line: `# CleanDesk Test Results Log`, then one status line:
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

## 6. Commit standard

- Format: `<subject one word lowercase>: <deliverable> [+ <deliverable>]`.
  Example: `project: standards + agents + buildplan + scaffold`.
- One commit per finished stage, made before starting the next stage.
- No conventional-commit prefixes, no emojis, no AI attribution footers.
- Never commit unless explicitly asked; commit only the files changed.

## 7. Deliverables

- Core write-up: `docjar/notebin/wk10/park.jones.cleandeskwk10.md` plus the
  same-named `.pdf` next to it.
- Test files: every fixture and test CSV used, in
  `docjar/notebin/wk10/testfiles/`.
- Final cleaned data: `docjar/notebin/wk10/testfiles/employee_data_cleaned.csv`.
- Force Clean report:
  `docjar/notebin/wk10/testfiles/force_clean_report.txt`.
- Manual auto-fix comparison:
  `docjar/notebin/wk10/testfiles/employee_data_manual_autofix.csv`.
- Also: the `.py` files with internal documentation, `results.md`,
  `README.md`, and `docjar/park.jones.psd.md`.
- The professor records the session in CherryTree and wants the exported PDF
  node with Jar's name in the filename. The Markdown file is the source of
  record; the PDF is exported from CherryTree or from the Markdown.
- Deliverable skeleton:

```
1. Header block: course/week, student, project, versions covered, date,
   environment, model used
2. Table of contents
3. Overview (what this round delivered, test count movement)
4. Code review (numbered subsections per module and issue rule)
5. Thoughts and prompt timeline (numbered subsections matching code review)
6. Screenshots and testing (chronological, each image captioned)
7. Test results summary (table)
8. Limitations and reflection (what worked, limitations, model log,
   what I would do differently)
9. Appendix: pytest output, problems-and-fixes table, files-touched table
```

## 8. README.md standard

Run and test commands, module map with one-line responsibilities, per-version
feature notes, and the data-safety rule. Kept current with each version bump.

## 9. Test data standard

The app must be exercised against these files. Each fixture gets a known
issue count and a pytest assertion. The exact fixture contract lives in
`tests/fixtures/README.md` and `buildplan.md` stage 9.

1. A perfectly clean file.
2. A file containing one duplicate.
3. A file containing blank rows.
4. A file containing missing values.
5. A file with invalid emails.
6. A file with inconsistent dates.
7. A file with mixed salary formats.
8. A file containing every supported problem.
9. A file with unexpected or missing columns.
10. An empty file.
11. `force_clean_cases.csv`: nine rows with duplicate, missing identity,
    missing phone, median fills, bounds clamps, ambiguous date, and
    duplicate id.

The real `data/employee_data_raw.csv` is also a baseline: 1,050 data rows,
12 columns, 1,036 unique employee ids, 14 duplicate ids and 14 duplicate
full rows, 381 blank cells. Force Clean must turn it into 1,031 cleaned rows
and 5 failed rows with 0 remaining issues. The app's counts must be
re-verified, not copied blindly.

## 10. Model handoff protocol

- One file per prompt. Paste the full file contents explicitly.
- Read `STANDARDS.md`, `buildplan.md`, the target module, and the relevant
  tests before writing a line.
- You run the command and paste the output back. Never invent command output.
- Update `docjar/prompts.md` after every exchange.
- Run `python3 -m pytest -v` after every change and log the real result in
  `results.md`.
- If a requirement is ambiguous, stop and ask Jar. Do not guess a rule that
  changes data.
