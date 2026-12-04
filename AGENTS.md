# AGENTS.md

Project rules for the Tier List App, the CIT 244: Python II final project.

Note: the request mentioned `agent.md`. This file is named `AGENTS.md` because that is the filename agent tooling loads automatically. Keep this as the single source of session rules.

## 1. Read first

Before changing code or docs, read:

1. `docs/professor.md` (client brief, authoritative constraints).
2. `docs/product-spec.md` (what to build and acceptance criteria).
3. `docs/architecture.md` and `docs/design.md` (how it is built).
4. `docs/integrations.md` (API rules).

If a request conflicts with the client brief, stop and surface the conflict.

## 2. Source of truth

| Topic | File |
| --- | --- |
| Assignment constraints | `docs/professor.md` |
| Features and acceptance | `docs/product-spec.md` |
| Modules and data model | `docs/architecture.md` |
| UI and interactions | `docs/design.md` |
| Providers and auth | `docs/integrations.md` |
| Milestones and deadline | `docs/roadmap.md` |

When behavior changes, update the matching doc in the same change. Do not leave docs stale.

## 3. Directory structure

```
docs/                 documentation and design references
src/tierlist/         application package
  models/             plain dataclasses, no Qt imports
  providers/          one module per media API
  services/           settings, filenames, export, paths
  ui/                 Qt widgets, dialogs, drag and drop
tests/                pytest suite
scripts/              submission build tooling
sample-tierlist/      committed sample HTML export used by the submission build
images-from-tests/    manual test screenshots, named for their stage
.env.example          documents that no credentials are required
pyproject.toml        project metadata and dependencies
shell.nix             native Qt runtime libraries for NixOS
run.sh                one-command launch wrapping nix-shell
```

Rules:

- `models/` and `services/` must not import Qt.
- `providers/` must not import UI code.
- `ui/` must not call provider APIs directly. Go through services.
- New top-level directories require a note in this file.
- `images-from-tests/` holds screenshots the author captures while testing the app manually. Files are named for the stage they document and are committed.

## 4. Python conventions

- Python 3.11+ unless the professor's environment dictates otherwise.
- Type hints on all public functions and methods.
- Dataclasses for data models.
- `snake_case` for functions, variables, modules. `PascalCase` for classes. `UPPER_CASE` for constants.
- Small functions, one responsibility. Delete dead code instead of commenting it out.
- No comments that restate the code. Docstrings on public modules, classes, and functions.
- Prefer standard library until a dependency earns its place.
- Pin dependencies in `pyproject.toml`.

## 5. Qt conventions

- Qt binding: PySide6 (decided December 2, 2026, official Qt for Python and LGPL). Do not mix bindings.
- Keep a single entry point in `app.py`.
- Long work never blocks the UI thread. Use worker signals.
- All user-facing errors are messages, not tracebacks.
- One refresh path after model mutation. Do not update widgets ad hoc from multiple places.

## 6. API and secrets

- All media sources are keyless: no accounts, logins, or API keys.
- `.env.example` documents that and reserves `.env` for future optional settings; `.env` stays git-ignored.
- If a secret is ever introduced, never commit, log, print, or export it.
- Every request has a timeout, a throttle, and a cache.
- Tests never call live APIs. Use recorded fixtures.
- Respect provider attribution and terms.

## 7. Documentation conventions

- Markdown, sentence-case headings.
- No em dashes. Use commas, colons, or parentheses.
- Mark unknowns as `TBD` rather than guessing.
- Link between docs with relative paths.
- Keep docs printable to PDF for submission.
- Update `docs/index.md` when adding a doc.

## 8. Testing and checks

- `pytest` for model, services, and provider parsing.
- Manual checklist for drag, swap, `Esc`, delete, settings, and each export format.
- Run tests before calling a task done.
- Commands (run inside `nix-shell`, which supplies the native Qt runtime libraries):
  - Setup: `uv venv && uv pip install -e ".[dev]"`
  - Tests: `.venv/bin/python -m pytest`
  - App: `.venv/bin/python -m tierlist`
- `uv run` is unusable in this checkout because the directory name contains a colon; call `.venv/bin/python` directly.
- Current status: 195 tests passing (models, editor, workers, providers, search dispatch, import, drag and drop including card rearrangement, settings, filenames, project IO, stats, export pipeline, HTML bundle with listing, statistics, wrapped titles, clamped notes, and offline completeness, PDF and PNG renderers, theme tokens, UI smoke); the app launches offscreen and on the desktop session; all six categories live with zero credentials; drag, drop, swap, move, Esc carry, instant expand, keyboard toggle and delete, settings, project save/load, all three exports with full card information and statistics wired; the M8 submission bundle builds (docs, aiconvo, and preview PDFs plus a source archive).

## 9. Commit style

Follow the user's global rule:

```
<subject>: <feature> + <feature> [+ ...]
```

- Subject for this repo: `tierlist`.
- One commit per finished stage.
- No conventional-commit prefixes, emojis, or AI attribution.
- Never commit unless explicitly asked. Then commit only changed files.

## 10. Working with the client brief

- `docs/professor.md` is the professor's prompt, treated as a business client reference.
- Concept approval is a blocking milestone. Do not present unapproved scope as final.
- The quality bar is "proud to show an employer": include tests, docs, and a clean repo.
- Submission is project files plus PDFs in the December 7 to 10 window.
- Do not edit `docs/professor.md`. Add derived requirements to `docs/product-spec.md`.

## 11. Definition of done for a task

- Behavior matches `docs/product-spec.md`.
- Docs updated.
- Tests added or updated and passing.
- No secrets or personal paths introduced.
- `README.md` and `docs/index.md` links still valid.
- The stage log in `docs/aiconvo/` is up to date.

## 12. Open decisions

Track here and resolve early:

- Project JSON schema and migrations.
- Linux portal detection for the file dialog.
- Packaging beyond the dev environment (installer or standalone build). The run command is decided: `nix-shell` plus `.venv/bin/python -m tierlist`.

## 13. AI conversation log

Every stage that changes files must leave an auditable transcript. This is a graded deliverable and feeds the submission PDF.

Rules:

- After a task is approved and implementation starts, write any prompts and AI replies not yet recorded to `docs/aiconvo/<stage>.md`.
- One file per stage. Use a zero-padded prefix and kebab-case stage name, for example `docs/aiconvo/03-media-sidebar.md`.
- Append within a stage. Never rewrite or reorder earlier entries. A new stage gets a new file.
- Separate speakers with `## USER` and `## AI` headings, in chronological order.
- User prompts are quoted verbatim, including typos, unless they contain secrets.
- AI replies may be abbreviated with `[trimmed]` for repeated tool output, but never invented or paraphrased as if verbatim.
- Redact API keys, tokens, and personal paths before writing.
- Finish a stage only after its log is up to date.
- These logs are exported to PDF for submission. See `docs/product-spec.md` section 15.

Template:

```markdown
# Stage: <name>

## USER
<verbatim prompt>

## AI
<response, tool actions summarized where long>

## USER
<next prompt>

## AI
<next response>
```
