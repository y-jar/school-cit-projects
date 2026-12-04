# Stage: export (M6)

## USER
commit.

this looks about right. proceed.

## AI
Committed the gap tweak as `tierlist: exact gap spacing + centered grid` (the author had confirmed it by hand), then executed the approved M6 export plan. [trimmed] repeated tool output where long.

- `services/filenames.py` gained a suffix parameter so collision resolution works per format (`.pdf`, `.png`).
- `services/export.py`: `ExportRequest`, `ExportResult`, `ExportError`, the format registry with runtime registration, the shared pipeline (output directory with a documents default, name resolution, dispatch, messages), and `preview_output_path` for the dialog. The default html exporter registers itself at the bottom of the module to avoid an import cycle with `export_html`.
- `services/export_html.py`: the bundle writer using Jinja2 templates from `src/tierlist/resources/html/` (`index.html.j2`, `card.html.j2`, `style.css`, `particles.js`). Images copy from the local cache or imports into `assets/media/` with hashed names and a `data.json` mapping; missing images become styled placeholder blocks; attribution footers on every page; particles skip under `prefers-reduced-motion`. The bundle builds in a `.partial` staging folder and renames into place, with cleanup on failure.
- `ui/exports/`: `painter.py` (shared grid-replica painting honoring title, background, gap, show titles, show numbers, and the presentation font), `pdf_render.py` (`QPdfWriter`, single landscape A4 page), `png_render.py` (`QImage` plus `QPainter`). Because services must stay Qt-free, the renderers live under `ui/` and `app.py` registers them into the service registry at startup. `services/images.py` gained `resolve_local_image` (services importing the cache utility; noted as a conscious call), which the grid now shares.
- Pillow was dropped from `pyproject.toml`, uninstalled, and the lock refreshed: both renderers are pure Qt.
- `ui/dialogs/export.py`: format chooser with per-format hints and a resolved-path preview. The ribbon Export action is enabled and relays through the sidebar. `MainWindow._open_export` composes the request (image paths, provider attributions) and runs `ExportWorker` off the UI thread; success shows a status message and opens the result: `index.html` in the browser for HTML, the file manager for PDF and PNG; failures are message boxes.
- Two implementation bugs found and fixed by the tests themselves: the PySide6 landscape orientation enum lives on `QPageLayout`, not `QPageSize`; and one test helper forgot to set `output_path`, leaking a stray bundle into the repo root, which was removed and the helper fixed. One accidental side effect of that leak: it proved the exporter writes exactly the documented layout.
- Live end-to-end verification through the real registry: all three formats exported from one project; the PDF begins with `%PDF-`, the PNG decodes, the bundle contains `index.html`, and a deliberately corrupt image file exercised the placeholder fallback in the painters.
- Tests: pipeline and registry (unknown format, empty registry, collision cap, defaults), full HTML bundle assertions (options applied, no hotlinks, hashed media, data.json, per-card pages, placeholder for missing art, attribution), failure cleanup with no `.partial` leftovers, PDF magic bytes, PNG decodability, missing-font notice, dialog mapping, request building. Full suite: 164 passed. The app launches offscreen and on the desktop session.
- Docs: roadmap M6 fully checked, architecture section 9 records the renderer decisions, the registry wiring, and the staging flow; integrations section 7 updated as built; product-spec and AGENTS open questions resolved; README and AGENTS status updated; this log.
