# STANDARDS.md - devdesk (CIT 244 wk8)

This is the core authority doc for this repo. Every AI session and every
human edit follows it. The current goal lives in
`notesjar/wk8/promptfromprofessor.md` (desktop dashboard app: time, date,
weather by zip, 2+ extra widgets, AI chat window).

Micro rules:
- No em dashes. Use commas, colons, or parentheses.
- Every file created or substantially edited carries a version comment.
- No commits unless explicitly asked.

## 1. Repo layout

```
devdesk .py sources    flat at repo root, one responsibility per module
docjar/                all documentation
  park.jones.psd.md    program development specification (filled first)
  notebin/wk8/         prompts, professor notes, final deliverable
  notebin/wk8/imgbin/  screenshots and images used by the deliverable
notesjar/              raw prompts from the professor (reference only)
results.md             full life-cycle test log (see section 5)
README.md              run commands + module map + per-version features
shell.nix              environment (pytest, requests, etc.)
.gitignore             runtime files only (caches, data files, secrets)
```

## 2. Naming

- Code: descriptive `snake_case` for variables and functions. Names say what
  the thing holds or does. Banned: single letters, senseless words, and
  things like `for i in cheese`. A loop over rows is `for row in rows`.
- Constants: `UPPER_SNAKE_CASE`, defined once, in the module that owns them.
  Other modules import them, never redeclare a copy.
- Modules: one responsibility per module. Layering follows domain /
  persistence / controller / view. The view layer calls the service and
  contains no business logic.
- Files and deliverables: repo files use the `park.` or `jones.park.` prefix
  where the professor expects a named document (deliverables, psd).

## 3. Code standards

- Header docstring in every `.py` file: my name, what the program does, how
  to use it (per dev-expectations.md).
- Version comment on its own line near the top of every file, e.g.
  `# version: 1.0`. Bump it whenever the module's behavior changes.
- Type hints on function signatures.
- Notable code gets comments: unique functions, constants, thresholds,
  branching decisions. Sane names carry the rest of the weight; comments do
  not replace readable code.
- Modular and reusable: functions do one thing, take parameters instead of
  reading globals, and are testable without the GUI running.
- Money and counts: use `Decimal`, never floats, where precision matters.
- Errors surface as messages, not crashes, at the view boundary.
- Deprecated/dead code is deleted, not commented out.

## 4. Versioning

- Format `vX.Y(.Z)`: major = restructure, minor = new feature, patch = fix.
- A version bump is declared once (commit + results.md) and reflected in the
  touched files' version comments, README, and the next deliverable.

## 5. results.md (full life-cycle log)

Format (mirrors a newest-to-archive run log):

- Header line: `# <App> Test Results Log`, then one status line:
  `Version: vX.Y | Latest run: date | Runner: command | N/N passed`.
- One `## vX.Y run - date (latest|archived, N/N passed)` section per
  version, newest at top, older versions marked archived.
- Each run section: one short paragraph on what the version added, then a
  test table (Cat | Area | Representative tests | Result).
- Failed tests get their own table: test/symptom | what went wrong | fix.
- A `## Thoughts (Jar)` section per version with `[AI INPUT]` placeholders;
  the AI drafts candidate thoughts, Jar edits or replaces them. The AI never
  fabricates a finished thought.
- Live-run snippets in fenced code blocks where relevant.

## 6. Commit standard

- Format: `<subject one word lowercase>: <deliverable> [+ <deliverable>]`.
  Example: `project: standards + agents + aireadthis`.
- One commit per finished stage, made before starting the next stage.
- No conventional-commit prefixes, no emojis, no AI attribution footers.
- Never commit unless explicitly asked; commit only the files changed.

## 7. Deliverables (output to the professor)

- Core deliverable: `docjar/notebin/wk8/park.jones.devdeskwk8.md` plus the
  same-named `.pdf` next to it.
- Also: the `.py` file(s) with internal documentation, `results.md`,
  `README.md`, and `docjar/park.jones.psd.md`.
- Deliverable skeleton (follows the accepted week-7 shape):

```
1. Header block: course/week, student, project, versions covered, date,
   environment
2. Table of contents
3. Overview (what this round delivered, test count movement)
4. Code review (numbered subsections per feature/fix, file references)
5. Thoughts and prompt timeline (numbered subsections matching code review)
6. Screenshots and testing (chronological, each image captioned)
7. Test results summary (table)
8. Limitations and reflection (what worked, limitations, AI/model log,
   what I would do differently)
9. Appendix: pytest output, problems-and-fixes table, files-touched table
```

## 8. README.md standard

Run and test commands, module map with one-line responsibilities, and
per-version feature notes. Kept current with each version bump.
