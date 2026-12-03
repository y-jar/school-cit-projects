# Stage: scaffold and grid (M1 + M2)

## USER
read dir, understand repo goals and steps. set up build prep. we will be building tormorrow. but i want to wake up with the session ready to approve.

## AI
Read the repo and all docs under `docs/`. Verified state: one commit (`fdd0f6c`, docs only, no application code), roadmap M1 unfinished, Python 3.13.18 system without pip, `uv` available, no Qt or pytest installed. Noted the schedule: the roadmap was written on a December 1 basis with a December 6 freeze, so the next session must land M1 (scaffold) plus M2 (core grid) together. Presented a 12-step build-prep plan with three embedded recommendations: PySide6 as the Qt binding, a `uv` venv with pinned deps, and combining M1 and M2 into the session. Listed the aiconvo log, docs sync, and a final pytest gate. Offered, but did not assume, stage commits.

## USER
alright do all work for dec 1&2(dont redo work.) adhear to agents.md

## AI
Executed the approved plan for M1 and M2, in order. [trimmed] repeated tool output where long.

Scaffold (M1):

- Wrote `pyproject.toml`: hatchling build, src layout, `requires-python >=3.11`, pinned deps (PySide6 6.12.1, httpx 0.29.0, jinja2 3.1.6, pillow 13.0.0, python-dotenv 1.2.4, dev pytest 9.2.0). `uv venv` created `.venv` on Python 3.14.6 and resolved exact pins from the first install.
- Created `src/tierlist/` skeleton: `__init__.py`, `__main__.py`, `app.py` (single entry point), `config.py` (env loading), `ui/theme.py` (charcoal-and-amber palette from design.md), and a minimal dark `MainWindow`. Offscreen smoke passed: the window ran the event loop and quit cleanly.
- Found `uv run` unusable in this checkout (the directory name contains a colon); all commands use `.venv/bin/python` directly. Documented in AGENTS.md section 8.

Addition beyond the approved step list (flagged): pip-installed PySide6 failed to import (`libGL.so.1` missing), a NixOS runtime-library issue. Added `shell.nix` (mkShell with makeLibraryPath: libglvnd, wayland, fontconfig, freetype, harfbuzz, glib, dbus, libxkbcommon, and the x11/xcb families) so the app runs inside `nix-shell`. Corrected three nixpkgs attr names after evaluation errors (xcbutilimage, xcbutilkeysyms, xcbutilrenderutil, xcbutilwm) and replaced deprecated xorg.* attrs.

Models (M2):

- `models/media.py`: `MediaItem` per architecture.md section 4.
- `models/project.py`: `Card` (with `display_title` and `display_year` override precedence), `PresentationOptions` (clamped columns, rows, gap), `TierList` (create, card_at, first_empty_index, assign, clear, swap, resize). No Qt imports.
- `tests/test_project_model.py`: 22 tests green, covering override precedence, blank-override fallback, clamping, swap moving full card content, resize grow/shrink, and missing-year behavior.

UI (M2):

- `ui/card.py`: `CardWidget` with the `+` empty state, placeholder image tile for sample media, single-click expansion via a 250 ms timer, double-click signal, hover-revealed delete button, and accent border when expanded.
- `ui/card_grid.py`: scrollable grid rebuilt from the model, spacing from the presentation gap, one refresh path.
- `ui/main_window.py`: controller owning the `TierList`; temporary Width/Height controls (replaced by the M3 ribbon Options panel); a Test menu seeding four sample media items (one with no title and no year, to exercise the missing-metadata path); `set_grid_size` kept public for the future Options panel.
- `ui/dialogs/card_editor.py`: modal editor with prefill from override then metadata, blank-or-four-digit year validation with an inline error, and `apply_to` writing the card.

Test crash and fix: the first full pytest run aborted in Qt's platform integration. Root cause: the desktop session exports `QT_QPA_PLATFORM=wayland;xcb`, and the conftest used `setdefault`, so pytest loaded the wayland plugin without its libraries and qFatal'd. Fixed by forcing `QT_QPA_PLATFORM=offscreen` in `tests/conftest.py` and adding the wayland package to `shell.nix`.

Verification:

- `tests/test_ui_smoke.py` (8 tests, offscreen, QTest-driven clicks) and `tests/test_card_editor.py` (9 tests) added. Full suite: 39 passed.
- App launch verified twice: offscreen (exit on auto-quit) and on the real desktop session, where a window opened and stayed alive until a timeout killed it.

Docs sync: AGENTS.md (binding decision, dev commands, shell.nix in the structure map, open decisions pruned), roadmap.md (basis revised to December 2, M1 and M2 checked, with notes on the temporary size controls and placeholder media tiles), README.md (status, stack, real quickstart), product-spec.md (resolved Qt question removed), architecture.md (decision recorded, dependency table and open decisions updated).

## USER
ran test. commit and present next stage.

## AI
The user confirmed the suite passes on their machine. Committed the stage as a single commit rather than the two offered earlier: the scaffold imports the grid modules, so splitting would leave an intermediate commit with a broken tree, and this session is one logged stage (`08-scaffold-and-grid`). The commit message follows the repo convention, covers scaffold, grid, tests, deps, and the Nix shell, and includes the log update above.

Then presented the next stage plan: M3 media sidebar (ribbon, panels, provider base and cache, TMDB first, then Internet Archive, last.fm, IGDB, Import image with a stopgap double-click placement until drag and drop lands in M4), with embedded decisions on QThreadPool workers and httpx, ready for approval as stage 09.

