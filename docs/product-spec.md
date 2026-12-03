# Product Spec: Tier List App

Status: Draft
Owner: Jar
Course: CIT 244: Python II (final project)

## 1. Purpose

This document defines what the Tier List App must do, who it is for, and how completion is judged. It is the product spec (PSD) for the final project. Implementation details live in [architecture.md](architecture.md), and the UI breakdown lives in [design.md](design.md).

## 2. Client brief

Source: [professor.md](professor.md). Treat this as the business client reference.

| Requirement | Detail |
| --- | --- |
| Deliverable | A self-chosen application, developed, coded, and tested over roughly 3 weeks. |
| Approval gate | Submit the concept to the professor for approval before building. Must be judged 200-level worthy. |
| Quality bar | Finished to a quality the author would proudly show a potential employer. |
| AI use | Explicitly allowed. |
| Submission | Project files and PDFs, submitted through the professor's drop point. No final exam; this assignment is the final. |
| Deadline window | Final exams are December 7 to 10. The project must be ready for submission in that window. |

Implications for this project:

- Concept approval was received on December 1, 2026, confirmed by the author, so the build is unblocked. Approval is recorded in [roadmap.md](roadmap.md) M0.
- Documentation, tests, and a clean repo are part of the quality bar, not extras.
- PDF deliverables must be generated from the docs, so the docs stay in Markdown and remain printable.
- Exact submission date and grading rubric are TBD until the professor provides them.

## 3. Problem statement

Building a tier list usually means fighting a web editor, losing work, and exporting a low-quality screenshot. This app gives a local desktop workspace where a user can assemble a tier grid from media they actually care about, rank it, annotate choices, and export a clean HTML, PDF, or PNG result.

## 4. Goals

- Make building and rearranging a tier grid fast and tactile (drag, drop, swap, delete).
- Pull media metadata and images from established sources instead of manual copy-paste.
- Produce shareable exports that look intentional.
- Keep the codebase small, readable, and testable enough to present to an employer.
- Ship a complete submission bundle: source, docs, AI conversation log, and a preview of screenshots, data, and stats in both HTML and PDF.

## 5. Non-goals

- Online accounts, sharing links, or a hosted backend.
- Real-time collaboration.
- Mobile support.
- A full media library or player.
- Perfect metadata coverage for every title.

## 6. Target users

- The author, making personal tier lists.
- A student or hobbyist who wants an offline, local-first tier-list tool.
- Anyone who needs a printable or presentable ranked grid from mixed media.

## 7. Functional requirements

### 7.1 Tier grid

- FR-1: Show a grid of cards. Empty cards display a `+` placeholder.
- FR-2: Grid size comes from the Options panel: Width sets the column count, Height sets the row count. Ranges TBD.
- FR-3: Cards hold one media item each.
- FR-4: A collapsed filled card shows the media image, the metadata title, and the year. It does not show the description.
- FR-4a: A single click on a filled card expands it in place to reveal the description. A second single click collapses it. Only one card is expanded at a time.
- FR-4b: A double click on a filled card opens the card editor for the description, title override, and year override.
- FR-4c: The editor pre-fills title and year from metadata. When they are missing (not found or manually imported), the fields are empty and editable.
- FR-4d: Title and year overrides, and the description, persist with the card content across save and load.
- FR-4e: Expansion is a UI state only and is not persisted.

### 7.2 Media sidebar and ribbon

- FR-5: The sidebar has a ribbon at the top with **Add items** and **Options** tabs, plus **Export** and **Settings** actions.
- FR-5a: Switching a ribbon tab swaps the panel content below it. The active tab lasts for the session.
- FR-5b: The **Add items** panel contains category tabs (Movies, TV, Games, Books, Music, Archive, Custom), the search bar, results, and **Import image**. Custom holds manual and imported items only, with no provider search.
- FR-5c: The **Options** panel contains the presentation controls: Title, Show Titles, Width (columns), Height (rows), Background Type, Background Color, Gap, and Show Numbers.
- FR-5d: **Export** and **Settings** stay reachable from any ribbon tab.
- FR-6: Provide a search bar that queries the relevant provider for the active category.
- FR-7: Show search results as a grid of thumbnails.
- FR-8: Provide an **Import image** button in the media sidebar that lets the user add a local image as card media when nothing is found via the APIs.
- FR-8a: The button opens a file picker for local images (PNG, JPG/JPEG, WebP, GIF). The selected image becomes a manual media item usable as a card.
- FR-8b: Keep the button visible at all times, and show it prominently in the empty and no-results states so it works when a provider search returns nothing.
- FR-8c: Allow adding manual media that is not an image (video or other non-image file) through the same import path where practical. GIFs count as images under FR-8a. Supported types beyond images are TBD.
- FR-8d: Validate the selection (file exists, is readable, has a supported extension). On failure show a message and do not create an item.
- FR-8e: Mark manual items as manual, not from a provider, and persist them across project save/load.
- FR-9: Load more results or handle paging where the provider supports it. Behavior TBD per provider.

### 7.3 Drag, drop, swap, delete

- FR-10: The user can pick a media item from the sidebar, which enters a "carry" state.
- FR-11: Dropping onto an empty card places the item and clears the carry state.
- FR-12: Dropping onto a filled card swaps the carried item with the card's current item, so the previous item becomes the carried item.
- FR-13: Pressing `Esc` cancels the carry state.
- FR-14: A delete widget removes the item from a card and returns the card to its `+` placeholder.
- FR-14a: Cards can be rearranged by dragging. Dropping a filled card onto an empty cell moves its full content and clears the source; dropping it onto a filled cell swaps the two cards' full contents. Description, title override, and year override transfer with the content.

### 7.4 Presentation options

Presentation options are saved with each project and applied to the exported list.

- OPT-1: Title text shown on the exported tier list.
- OPT-2: Show Titles toggle controls whether card titles appear.
- OPT-3: Width sets the grid column count (for example 5).
- OPT-4: Height sets the grid row count (for example 5).
- OPT-5: Background Type selects the export background. Start with Color.
- OPT-6: Background Color sets the export background color.
- OPT-7: Gap sets spacing between cards, in pixels.
- OPT-8: Show Numbers toggles card numbering.
- OPT-9: Changing an option updates the preview and is saved with the project.
- OPT-10: Background Type values beyond Color (image or gradient) are TBD.

### 7.5 Settings

- FR-15: File output directory, shown as a path field with a browse control.
- FR-16: File format template, with tokens such as date, time, and spacer. A preview shows how the sequential filenames resolve.
- FR-17: Presentation font: pick the font family used in HTML, PDF, and PNG exports. Show a live preview. App UI keeps its own theme font.
- FR-18: Save settings and restore them on next launch.
- FR-18a: Settings related to project save behavior. Specific options TBD.

### 7.6 Export

- FR-19: Offer three formats: HTML, PDF, and PNG.
- FR-20: After choosing a format, open a file explorer popup. If a portal is detected, use it.
- FR-21: Write the export into the chosen directory using the configured filename template.
- FR-22: HTML export creates a directory, not a single file, named from the template.
- FR-22a: Copy every media image used by the list into the export directory so the result works offline.
- FR-22b: Write `index.html` with the tier grid, one HTML page per card containing its description, `assets/style.css`, `assets/particles.js`, and `assets/media/`. Include `data.json`.
- FR-22c: Link cards to their detail pages with relative paths. The exported bundle must open from a local folder with no server.
- FR-22d: Apply the presentation options (title, titles, columns, rows, background, gap, numbers) to the HTML.
- FR-22e: Apply the project theme: charcoal background, amber accent, muted text, card hover, and drifting amber particles. Do not copy another site's layout.
- FR-22f: Include provider attribution in the exported pages.
- FR-22g: Every export lists all card information, including descriptions: HTML gains a statistics section and an all-cards table (number, title, year, source, description) plus a source line on each card page; PDF appends listing pages with word-wrapped descriptions; PNG carries the statistics line.
- FR-22h: Every export presents media statistics: filled and empty counts, per-source counts, the year span, and the number of cards with notes.
- FR-23: For HTML, open the exported `index.html` in the default browser.
- FR-24: If no format is chosen, show an error and return to the main app without exporting.
- FR-25: On failure, remove the partial export directory and leave no half-written bundle.

### 7.7 Project persistence

- FR-26: Save and load a tier list project, including cards, descriptions, overrides, and presentation options. Storage format TBD (JSON is the working assumption).

## 8. User flows

### 8.1 Build a tier list

1. Launch the app. Empty grid with `+` cards is shown.
2. Pick a category tab, type a search, view results.
3. Drag a result onto a card.
4. Drop onto another card to swap, or drop elsewhere to keep carrying.
5. Press `Esc` or use the delete widget to cancel or clear.
6. Single click a card to expand it and read the description. Click again to collapse.
7. Double click a card to edit the description, title, and year, including when metadata is missing.
8. Repeat until the grid is complete.

### 8.2 Export

1. Open settings. Set output directory, filename template, and presentation font.
2. Open the **Options** ribbon and set the title, grid size, gap, background, and toggles.
3. Choose export format (HTML, PDF, or PNG).
4. Confirm the destination in the file explorer popup.
5. For HTML, the app creates a folder with the grid page, per-card pages, media, styles, and particles, then opens `index.html` in the browser.
6. For PDF or PNG, the app writes a single file. Empty selection returns to the app with an error.

## 9. API requirements

Media search and images come from five keyless providers. Full detail is in [integrations.md](integrations.md).

| Provider | Category |
| --- | --- |
| Cinemeta | Movies |
| TVmaze | TV |
| GameLegend | Games |
| Internet Archive | Books, Archive |
| MusicBrainz | Music |

Requirements:

- No provider requires credentials, accounts, or logins. The app works fully automatically.
- Each provider gets an isolated client module with a shared result shape.
- Results are cached locally to reduce calls and support repeat searches.
- Provider errors degrade to a clear message and manual media entry.
- Provider attribution and terms are shown where required.

## 10. Non-functional requirements

- Runs on Linux desktop first. Cross-platform behavior is best-effort.
- No secrets, tokens, or personal paths in the repository.
- Type hints and docstrings on public functions.
- Automated tests for data model, filename templating, and export selection logic.
- Startup under a few seconds on a normal laptop with no network.
- Graceful handling of offline mode: cached results still usable.

## 11. Out of scope

- Video editing or media transcoding.
- Scraping providers that do not offer an API.
- Cloud sync.
- User accounts.

## 12. Acceptance criteria

The project is done when:

- A new user can build, edit, and clear a tier grid without instructions.
- Drag, drop, swap, `Esc`, and delete all behave as specified.
- A filled card drags to an empty cell (move) and to a filled cell (swap), with notes and overrides transferring.
- Collapsed cards show media, title, and year. Single click toggles the description, double click opens the editor.
- Missing or manually imported titles and years are editable, and edits persist.
- The presentation font applies to HTML, PDF, and PNG exports.
- The sidebar ribbon switches between **Add items** and **Options** panels.
- Presentation options change the preview and persist with the project.
- Search returns results for every category; all providers are keyless.
- Manual media entry works when a provider is unavailable.
- **Import image** adds a local image as card media, including when a search returns no results.
- All three export formats produce valid output in the configured directory.
- Exports list every card with title, year, source, and description, and include media statistics.
- HTML export is a self-contained directory with `index.html`, per-card pages, media, CSS, and particles. It opens offline.
- The HTML export uses the project theme and presentation options, not another site's layout.
- Settings survive an app restart.
- No secrets are present in the repository.
- Docs, including this spec, are printable to PDF for submission.

## 13. Open questions

- Project storage format and schema versioning.
- Default presentation font, and the fallback when the chosen font is not installed.
- Whether exported HTML bundles font files or relies on installed system fonts.
- Expansion animation and whether the grid reflows or overlays neighbors.
- Whether **Export** is a ribbon tab or a standing action.
- Background Type values beyond Color (image or gradient).
- Per-card page naming and ordering scheme.
- Provider rate limits and required attribution wording.
- Exact submission date, allowed file list, and grading rubric.

## 14. Glossary

- Card: one cell in the tier grid holding a media item.
- Carry state: the temporary state after picking media until it is dropped or cancelled.
- Tier grid: the arranged collection of cards.
- Media item: a movie, show, game, book, track, archive item, or manual file.
- Client brief: the professor's assignment prompt in [professor.md](professor.md).

## 15. Submission deliverables

The submission bundle is more than the app. It must include:

1. Project files: source, tests, `pyproject.toml`, and docs.
2. AI conversation log: Markdown files under `docs/aiconvo/`, one per stage, with clear `## USER` and `## AI` separation. Exported to PDF.
3. Preview page in HTML: screenshots, exported sample data, and project stats (for example test results, provider support, export formats, file counts).
4. Preview page in PDF: the same screenshots, data, and stats rendered for print.
5. Documentation PDF: the Markdown docs, including the product spec, exported to PDF.

Rules:

- The AI log records prompts verbatim (secrets redacted) and keeps speakers clearly separated. See `AGENTS.md` section 13.
- The HTML preview and its PDF are generated from the same content so they do not drift.
- Do not include secrets, API keys, tokens, or personal paths in any deliverable.
- The exact file list and drop point are TBD from the professor.
- See [roadmap.md](roadmap.md) M8 for the submission checklist.
