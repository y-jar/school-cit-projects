# Roadmap

Status: Revised, day-based
Deadline window: December 7 to 10 (from [professor.md](professor.md))
Schedule basis: revised December 2, 2026. Build days December 2 through 6 remain, then submission. M1 and M2 were completed December 2; the day targets from M3 onward still hold.
Related: [product-spec.md](product-spec.md), [architecture.md](architecture.md)

Milestones are ordered so each one leaves the app runnable. Targets are day-based. All planned features ship; if a day runs long, work within the day is reordered, not cut. Exact submission date and rubric are TBD from the professor.

## M0: Concept approval (done)

- [x] Write a one-page concept summary from [product-spec.md](product-spec.md).
- [x] Send to the professor for approval.
- [x] Record approval: received December 1, 2026, confirmed by the author. Build is unblocked.

## M1: Scaffold (target: December 1)

- [x] Documentation set: README, product spec, integrations, design, architecture, roadmap.
- [x] Repo rules in `AGENTS.md`.
- [x] Decide PyQt6 vs PySide6. Decided: PySide6 6.12.1.
- [x] Create `pyproject.toml`, package skeleton under `src/tierlist/`, and `.env.example`.
- [x] Add a runnable empty main window.

## M2: Core grid (target: December 2)

- [x] `MediaItem`, `Card`, `TierList`, and `PresentationOptions` models with tests, including `year` and overrides.
- [x] Card grid renders empty `+` placeholders.
- [x] Width and Height change grid size, through temporary size controls until the M3 ribbon Options panel lands.
- [x] Collapsed cards show media, title, and year. Provider images land in M3; sample media renders a placeholder tile.
- [x] Single click expands and collapses a card in place to show the description.
- [x] Double click opens the editor for description, title override, and year override.
- [x] Delete widget clears a card.

## M3: Media sidebar (target: December 3)

- [x] Sidebar ribbon: Add items and Options tabs, panel swapping. Export and Settings actions are present and disabled until their stages.
- [x] Add items panel: category tabs, search bar, results grid, Import image.
- [x] Options panel: title, show titles, width/height, background, gap, show numbers. Absorbed the temporary M2 size controls.
- [x] Provider base protocol and shared cache.
- [x] One provider end to end: Internet Archive, verified live keyless. (TMDB, IGDB, and last.fm clients were built here, then removed: last.fm over its Pro paywall, TMDB and IGDB in the December 2 keyless pivot. See `docs/aiconvo/11-keyless-pivot.md`.)
- [x] Remaining providers: last.fm (later swapped to MusicBrainz over its Pro paywall), Internet Archive, IGDB.
- [x] **Import image** button: file picker, validation, manual media item, offline fallback. Double-click placement was a stopgap, removed in M4.
- [ ] Manual media entry path for non-image files (TBD scope, deferred with FR-8c).
- [x] Missing-credential and offline states.

## M4: Drag, drop, swap (target: December 4, morning)

- [x] Custom MIME payload and drag source. Tiles start drags on a press-and-move threshold, with thumbnail cursors.
- [x] Drop on empty card assigns.
- [x] Drop on filled card swaps; the card's full content (notes and overrides) becomes the new carry.
- [x] `Esc` cancels carry via a window shortcut.
- [x] Drop-outside keeps carry; the sidebar carry strip allows re-dragging the displaced item.
- [x] Visual states for carrying (status bar and carry strip), valid target (2px amber border), and swap (displaced content visible in the strip).
- [x] Drag a filled card onto another cell: moves to an empty cell, swaps with a filled one, notes and overrides transfer. Added December 3, 2026, during M6 testing.

## M5: Settings and persistence (target: December 4, afternoon)

- [x] Settings dialog with output directory and filename template.
- [x] Token buttons (date, time, spacer) and live preview of the next three resolved names.
- [x] Presentation font picker (`QFontComboBox`) with a live sample. The fallback check lands at export time in M6, per architecture.
- [x] Settings load/save and restore on launch, stored at `~/.config/tierlist/settings.json`.
- [x] Project save/load as versioned JSON, through the Project menu (New, Open..., Save...), with a migration hook and manual items included.

## M6: Export (target: December 5)

- [x] Format chooser: HTML, PDF, PNG, with a resolved-path preview.
- [x] Filename and directory resolution with collision handling, per format suffix.
- [x] HTML export directory bundle: `index.html`, per-card pages, media, CSS, particles, `data.json`.
- [x] Copy and hash media, with placeholder fallback and offline support.
- [x] Apply presentation options and theme tokens to the HTML.
- [x] Provider attribution in exported pages (footers on index and card pages).
- [x] Atomic directory write and failure cleanup, via a `.partial` staging folder renamed into place.
- [x] Open `index.html` in the browser after an HTML export.
- [x] PDF export via `QPdfWriter`, single landscape page.
- [x] PNG export via `QImage` and `QPainter`.
- [x] All exports apply the presentation font, with fallback and a notice when the family is missing.
- [x] File explorer popup via `QDesktopServices` (xdg-open). Portal detection stays deferred as an open decision for the file dialog.
- [x] No-format error path, surfaced as a message.
- [x] Exports list all card information with descriptions and present media statistics, from `services/stats.py`. Added December 3, 2026, before M7: HTML statistics section plus all-cards table, PDF listing pages, statistics line on PDF and PNG.

## M7: Quality pass (target: December 6)

- [x] Tests for models, filenames, export selection, provider parsing, year mapping, overrides, and HTML bundle layout. Audited the existing suites and added `leading_year` parsing and theme-token tests.
- [x] Manual offline check of an exported HTML folder. Added an automated asset-completeness test that caught a real bug (card-page images had a wrong relative path, now `../assets/media/...`); the human browser check lives in `docs/manual-checklist.md`.
- [x] Theme check against the webjar palette, without copying its layout. `tests/test_theme.py` locks every token to its design hex value.
- [x] Keyboard accessibility and focus order. Cards are focusable in grid order; Enter or Space toggles, Delete clears, and focus shows an amber border.
- [x] Empty, loading, error, and offline states reviewed and documented in `docs/manual-checklist.md`.
- [x] In-flight image download dedup: the window and the sidebar panel track pending URLs so a refresh no longer spawns duplicate workers.
- [x] Packaging or a clear run script: added `run.sh`, and README documents the `nix-shell` plus `uv` path.
- [ ] Screenshots added to docs: captured in `images-from-tests/`; the M8 preview page will surface them.

## M8: Submission prep (freeze December 6, submit December 7 to 10)

- [x] Freeze features. No new features after M8; only fine-tuning tweaks.
- [x] Finalize `docs/aiconvo/` stage logs and export them to PDF, via `scripts/build_submission.py`.
- [x] Build the HTML preview page: screenshots, exported sample data, project stats.
- [x] Export the preview page to PDF.
- [x] Export docs to PDF.
- [x] Verify the bundle contains project files, docs PDF, AI conversation PDF, and preview HTML plus PDF.
- [x] Verify no secrets or personal paths in the repo or PDFs. The one literal home path in a test was scrubbed; the secret scan reports clean.
- [ ] Run the full manual test checklist.
- [ ] Submit the bundle in the December 7 to 10 window.

## Risk log

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Late scope creep | Submit-ready state delayed | Freeze features December 6; new ideas go to future work, not this window. |
| Community keyless sources (Cinemeta, GameLegend) have no SLA | A category could go dark near submission | Every provider sits behind a one-file seam; cached results and Import image still work. |
| PDF/PNG rendering takes longer than expected | Export incomplete | Start the export spike early on December 5; fall back to the Qt paint path. |
| A day runs long | Next milestone slips | Reorder within the day plan; scope stays complete, hours extend. |
| No rubric yet | Quality target unclear | Keep docs and tests strong, ask professor for the rubric. |
| last.fm Pro paywall (closed) | Music search would need a paid subscription | Music swapped to keyless MusicBrainz on December 2, 2026; the last.fm client was removed. |
