# Architecture

Status: Draft
Related: [product-spec.md](product-spec.md), [integrations.md](integrations.md), [design.md](design.md)

## 1. Summary

A local-first Python desktop app. Qt provides the UI, drag and drop, dialogs, and rendering. A small model layer owns the tier list state. Provider clients fetch media metadata. A service layer handles settings, filename templating, and export. No backend, no accounts.

Framework decision: PySide6, chosen December 2, 2026 for official Qt for Python support and LGPL licensing. No compatibility shim is needed.

## 2. Proposed module layout

```
pyproject.toml
.env.example
README.md
AGENTS.md
docs/
src/
  tierlist/
    __init__.py
    __main__.py
    app.py                 entry point, QApplication setup
    config.py              paths, env loading, constants
    models/
      __init__.py
      media.py             MediaItem
      project.py           TierList, Card
    providers/
      __init__.py
      base.py              MediaProvider protocol, errors
      cinemeta.py
      tvmaze.py
      gamelegend.py
      internet_archive.py
      musicbrainz.py
      cache.py             disk cache for responses and metadata
    services/
      settings.py          load/save user settings
      filenames.py         template tokens and resolution
      export.py            format registry and shared pipeline (no Qt)
      export_html.py       HTML bundle writer
      media_search.py      category-to-provider dispatch used by the UI
      images.py            image downloads and local image resolution
      media_import.py      validate and import local images
    ui/
      __init__.py
      main_window.py
      ribbon.py            sidebar ribbon tabs and actions
      sidebar.py
      workers.py           search, image, and export worker threads
      panels/
        add_items.py       categories, search, import, results, carry
        options.py         presentation options controls
      exports/
        painter.py         shared grid replica painting
        pdf_render.py      QPdfWriter exporter
        png_render.py      QImage exporter
      card_grid.py
      card.py
      dragdrop.py          MIME types, payload encode/decode
      theme.py
      dialogs/
        card_editor.py
        settings.py
        export.py
    resources/
      styles.qss
      html/
        template.html
        card.html
        style.css
        particles.js
        placeholder.png
tests/
  test_project_model.py
  test_filenames.py
  test_export.py
  providers/
    test_parsing.py
```

## 3. Layers

- UI layer (`ui/`): widgets, dialogs, drag and drop. Holds no provider or file logic.
- Model layer (`models/`): plain Python dataclasses. No Qt imports. Fully unit testable.
- Provider layer (`providers/`): HTTP calls, parsing, caching. Returns `MediaItem`.
- Service layer (`services/`): settings, filenames, export, browser, path checks.
- Entry point (`app.py`): wires everything and starts the Qt event loop.

Dependency rule: UI depends on services and models. Services depend on models. Providers depend on models. Models depend on nothing.

## 4. Data model

```python
@dataclass
class MediaItem:
    id: str
    provider: str
    title: str
    year: int | None
    subtitle: str | None
    image_url: str | None
    page_url: str | None
    media_type: str
    raw: dict | None = None

@dataclass
class Card:
    index: int
    item: MediaItem | None
    description: str = ""
    title_override: str | None = None
    year_override: int | None = None

@dataclass
class PresentationOptions:
    title: str = "Tier List"
    show_titles: bool = True
    columns: int = 5
    rows: int = 5
    background_type: str = "color"
    background_color: str = "#1a1a1a"
    gap: int = 20
    show_numbers: bool = False

@dataclass
class TierList:
    cards: list[Card]
    options: PresentationOptions = field(default_factory=PresentationOptions)
    name: str = "Untitled"
    schema_version: int = 1
```

Rules:

- Presentation options are project data, saved and loaded with the tier list.
- Clamp columns and rows to supported ranges. Gap is pixels, bounded.
- `background_type` starts with `"color"`. Image and gradient are TBD.
- The active ribbon tab is UI state only, not serialized.

- `year` is optional because providers and manual imports may not supply one.
- `title_override` and `year_override` win over `MediaItem` values when set.
- On swap, the whole card content (item, description, overrides) moves with the media, so notes stay attached to the title they describe.
- Expanded state lives in the UI and is never serialized.

Project persistence: JSON on disk with a `schema_version` field. Serialize `MediaItem` without secrets. Loading an older schema goes through a migration function.

## 5. UI and event flow

- `MainWindow` owns a `TierList` and renders `CardGrid` plus `Sidebar`.
- `Sidebar` hosts `RibbonBar` at the top and swaps between `AddItemsPanel` and `OptionsPanel`.
- The active ribbon tab is UI state. Switching tabs does not mutate the project.
- `OptionsPanel` edits `PresentationOptions` through the controller and triggers the normal refresh path.
- User actions emit Qt signals. `MainWindow` (or a small controller object) mutates the model, then calls a single refresh path.
- Sidebar search runs in a worker, not on the UI thread.
- Single click toggles a card's expanded state, showing or hiding the description. One card is expanded at a time.
- Double click opens `CardEditorDialog` for description, title override, and year override.
- Settings and export are modal dialogs returning results to `MainWindow`.

Click disambiguation:

- A single click toggles expansion immediately on press.
- A double click still opens the editor: Qt delivers the second press as a `MouseButtonDblClick` event, so the card briefly expands before the dialog opens.
- Changed December 3, 2026 from a 250 ms timer, which felt sluggish in use; the earlier design delayed every single click so a double click could be recognized cleanly.
- Expansion is UI state only and is not written to the project.

Concurrency:

- Decided December 2, 2026: workers are daemon Python threads (`threading.Thread`) that emit Qt signals, which Qt queues back to the UI thread.
- QThreadPool plus QRunnable was tested first and rejected: pool-thread event posts and signal emissions are dropped silently in this PySide6 6.12.1 environment, while plain Python threads deliver reliably. The probe series is recorded in `docs/aiconvo/09-media-sidebar.md`.
- Workers emit success or error signals; the UI thread applies results.
- A generation counter on the Add items panel ignores results from a superseded search.
- Workers guard their emits so a receiver deleted at shutdown is ignored rather than raising.

## 6. Drag and drop

- Result thumbnails start a drag with a custom MIME type, for example `application/x-tierlist-media`.
- The payload is JSON: provider, id, title, image URL, page URL, media type, and, for card drags, the source cell index.
- Cards accept the MIME type. On drop:
  - Empty card: assign the item.
  - Filled card: swap. The previous item becomes the active carry payload so the user can place it again.
- Cards are also drag sources. A card drag carries its source index in the payload:
  - Drop on an empty cell: `TierList.move` transfers the full content (item, description, overrides) and clears the source.
  - Drop on a filled cell: `TierList.swap` exchanges the full contents of both cells, so notes stay attached.
  - Drop outside any card: nothing changes; the card stays put.
- `Esc` clears the carry state. Implement with a `QShortcut` on the main window.
- The delete widget clears a card through the same model mutation path.
- Dropping outside any card keeps the carry state and shows a subtle hint.
- Single clicks fire on mouse release so a press can still become a drag.

Edge cases:

- Dropping the same item onto its own card is a no-op.
- A card drag onto its own cell is a no-op.
- Stale image downloads after a swap must not overwrite the new item.
- Clearing a card while a details fetch is pending must cancel or ignore the result.

## 7. Provider layer

- `providers/base.py` defines the `MediaProvider` protocol, a `ProviderError` type, and normalization helpers.
- Each module owns its endpoints, auth, and response parsing.
- A shared `cache.py` stores JSON responses and downloaded images on disk with TTLs.
- A rate limiter per provider prevents quota violations.
- All providers are keyless; no credentials are read, stored, or configured.
- Provider failures surface as messages; no tab is ever disabled for credentials.

See [integrations.md](integrations.md) for endpoints and attribution.

### 7.1 Manual image import

The **Import image** button covers the case where no provider returns the media the user wants.

- `services/media_import.py` validates the picked file: it exists, is readable, has a supported extension (PNG, JPG/JPEG, WebP, GIF), and is within a size limit. Limits TBD.
- Valid files become a `MediaItem` with `provider="manual"` and a stable local id, for example `manual:{sha256-prefix}`.
- Default behavior: copy the image into a per-project assets directory so the project survives the original file moving. Referencing the original path instead is TBD.
- Import does not call any provider and works offline with no credentials.
- Errors return a typed result with a user-facing message. No card is created on failure.
- The UI shows the imported item in the sidebar results area, ready to drag onto a card like any provider item.
- Manual items serialize with the project and reload without re-importing.

## 8. Settings

- Settings are stored in the platform config directory as JSON, at `XDG_CONFIG_HOME/tierlist/settings.json` (path resolved in `config.py`).
- Fields implemented in M5: output directory, filename template, presentation font. Default format, window geometry, theme, and provider preferences stay deferred.
- Presentation font applies to HTML, PDF, and PNG exports only. The app UI keeps its theme font.
- Resolve the font at export time. If the family is unavailable, fall back to the default and surface a notice.
- Presentation options (title, grid size, gap, background, toggles) are project data in `PresentationOptions`, not app settings.
- No credentials exist, so nothing secret is ever stored in settings.
- `filenames.py` owns token expansion and collisions, decided December 3, 2026: tokens are `{date}` (`YYYY-MM-DD`), `{time}` (`HHMMSS`), and `{spacer}` (`_`); unknown tokens stay as written; an empty template resolves to `tierlist`; existing names take `_1`, `_2`, ... capped at 100, then a typed error.
- Project files are versioned JSON with `schema_version`; loading an older schema goes through a migration hook, and a newer schema is refused with a message.

## 9. Export pipeline

- `services/export.py` exposes a registry mapping format name to an exporter.
- Shared steps: validate output directory, resolve name from template, resolve the presentation font, render, write atomically, surface errors.
- Font handling: HTML sets the font via CSS `font-family`; PDF and PNG set it via `QFont`. Missing families fall back to the default.
- HTML: `services/export_html.py` builds a directory bundle from `TierList` and `PresentationOptions`, staged under a `.partial` sibling and renamed into place, with cleanup on failure.
- PDF and PNG, decided December 3, 2026: pure Qt rendering. `ui/exports/pdf_render.py` paints a single landscape A4 page through `QPdfWriter`; `ui/exports/png_render.py` paints the same grid replica onto a `QImage`. The shared paint routine is `ui/exports/painter.py`.
- Because services must stay Qt-free, the Qt renderers live under `ui/exports`, and `app.py` registers them into the service-layer format registry at startup. Pillow was dropped from the dependencies since nothing needs it.
- File chooser: prefer the Qt native dialog, which uses the desktop portal when available. Fallback to `QFileDialog` non-native mode. Portal detection method TBD.
- On error, remove temp files or the partial directory and surface a message.
- The presentation font is resolved at export time; a missing family falls back to the default and the result message carries a notice.
- Export completeness, added December 3, 2026: every export carries full card information and media statistics from `services/stats.py` (filled and empty counts, per-source counts with display labels, year span from display years, notes count). HTML shows a statistics section and an all-cards table on `index.html` (number, title, year, source, description) plus a source line on each card page; PDF draws the statistics line under the title and appends listing pages with word-wrapped descriptions; PNG draws the same statistics line and stays a visual replica.

### 9.1 HTML bundle

Layout:

```
<export-name>/
  index.html
  data.json
  cards/
    card-<index>.html
  assets/
    style.css
    particles.js
    media/
      <hash>.<ext>
```

Steps:

1. Create a `.partial` staging directory next to the destination and remove it on any failure.
2. Resolve every card image from the local cache or the imported asset; a missing image renders a styled placeholder block, so the bundle never hotlinks and never fails.
3. Copy images into `assets/media/` with sanitized, hashed filenames. Never reuse user paths.
4. Render `index.html` from `resources/html/index.html.j2` with the grid, presentation options, and relative links to detail pages.
5. Render one page per filled card from `resources/html/card.html.j2`, including title, year, description, and the source page link.
6. Copy `resources/html/style.css` and `resources/html/particles.js`; the presentation font is set inline on `body` with a system fallback stack. Particles skip themselves under `prefers-reduced-motion`.
7. Write `data.json` with the project data, description text, and relative media paths.
8. Add the provider attribution footer to the index and every card page.
9. Atomically rename the staging directory to the final name, then open `index.html` in the browser.

Rules:

- Relative links only. The bundle must work offline from a folder, no server.
- No external fonts, scripts, or CDNs.
- Sanitize every path segment and reject traversal.
- Theme tokens come from the webjar-derived palette in `docs/design.md`. Do not copy the webjar layout.
- Manual imports are copied like any other media.
- Export is read-only with respect to the project.

## 10. Error handling

- Provider errors: typed results, user-readable messages, keep cached data visible.
- Filesystem errors: catch permission and missing-directory cases, report the path.
- Export errors: never leave partial files.
- Unhandled exceptions: log to a local log file, show a crash dialog in development builds.

## 11. Testing

- `pytest` for model, filename templating, export selection, year normalization, presentation option serialization, and provider parsers.
- HTML bundle tests cover directory layout, relative links, media copying, per-card pages, option application, theme assets, and failure cleanup.
- Tests cover override precedence: `title_override` and `year_override` beat metadata, and blank values fall back.
- Provider tests use recorded fixtures, never live network calls.
- A small manual test checklist covers drag, swap, `Esc`, delete, expand/collapse, double-click editing, ribbon panels, options, and each export format.
- Check that an exported HTML folder opens offline with working links, images, descriptions, particles, and attribution.
- Target: model and services have high coverage; UI tested manually unless a Qt test harness is added.

## 12. Dependencies (proposed)

| Purpose | Candidate |
| --- | --- |
| GUI | PySide6 6.12.1 (installed) |
| HTTP | `httpx` |
| Image handling | Pillow, if export or thumbnails need it |
| HTML templating | Jinja2, if the HTML export is non-trivial |
| Testing | pytest |

Pin versions in `pyproject.toml` once chosen.

## 13. Security and hygiene

- No secrets in the repo, logs, exports, or screenshots.
- Sanitize filenames and reject path traversal from user input.
- Validate output paths before writing.
- Respect provider terms and attribution.

## 14. Open decisions

- JSON project schema details and migration policy.
- PDF and PNG rendering approach.
- Portal detection on Linux.
- Background Type values beyond color.
- Whether exported HTML bundles font files or uses system fonts.
- Whether particles pause under `prefers-reduced-motion`.
- Whether to support Windows and macOS in the first release.
