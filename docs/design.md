# Design

Status: Draft
Source: [basicthoughts](brainstorm/basicthoughts) and the Excalidraw exports in [brainstorm/excalidraw](brainstorm/excalidraw).

The sketches define a dark, minimal desktop layout: a narrow sidebar on the left for finding media, and a large card grid on the right for building the tier list.

## 1. Screen map

| Asset | Screen | What it defines |
| --- | --- | --- |
| [mainGUI.png](brainstorm/excalidraw/mainGUI.png) | Main window | Sidebar controls, grid layout, card placeholders, description popup trigger. |
| [settingsPopup.png](brainstorm/excalidraw/settingsPopup.png) | Settings dialog | Output directory, filename template, token buttons, preview list. |
| [exportPopup.png](brainstorm/excalidraw/exportPopup.png) | Export flow | Format chooser, file explorer popup with portal detection, write and open behavior. |
| [description.png](brainstorm/excalidraw/description.png) | Requirements sketch | Feature list that drives the product spec. |

## 2. Main window

Layout:

```
+--------------------------------------------------------------+
|  +----------------+   +------------------------------------+  |
|  | [Add][Options] |   | Card grid                          |  |
|  |        [Export]|   |  [ + ] [ + ] [ + ] [ + ]           |  |
|  |            [*] |   |  [ + ] [ + ] [ + ] [ + ]           |  |
|  |  tabs tabs     |   |  [ + ] [ + ] [ + ] [ + ]           |  |
|  |  [ search... ] |   |                                    |  |
|  |  [Import img]  |   |                                    |  |
|  |  [r][r][r]     |   |                                    |  |
|  |  [r][r][r]     |   |                                    |  |
|  +----------------+   +------------------------------------+  |
+--------------------------------------------------------------+
```

The `[*]` is the Settings gear. **Add** and **Options** swap the sidebar panel below the ribbon. **Export** and Settings stay visible on every tab.

### 2.1 Sidebar ribbon

- Ribbon tabs: **Add items** and **Options**.
- Actions: **Export** and **Settings** (gear), right aligned.
- Switching tabs swaps the panel below. The active tab is kept for the session.
- No card amount control in the ribbon. Width and Height moved to Options.

### 2.1.1 Add items panel

From the request image with Movies, TV, Games, Books, Music, Archive, and Custom tabs:

- Category tabs with icons: Movies, TV, Games, Books, Music, Archive, Custom.
- Custom lists manual and imported items only. No provider search runs on it.
- Search bar with magnifier and submit.
- **Import image** button, always visible.
- Results: scrollable thumbnail grid. Each result is draggable.
- Empty and no-results states show a prominent **Import image** button.

### 2.1.2 Options panel

From the request image with Title, Show Titles, Width, Height, Background Type, Background Color, Gap, and Show Numbers:

| Control | Type | Default | Notes |
| --- | --- | --- | --- |
| Title | Text field | Project name | Displayed on the export. |
| Show Titles | Toggle | On | Controls card titles in the export. |
| Width | Slider | 5 | Grid columns. Range TBD. |
| Height | Slider | 5 | Grid rows. Range TBD. |
| Background Type | Dropdown | Color | Image and gradient TBD. |
| Background Color | Color swatch | `#1a1a1a` | Export background. |
| Gap | Slider | 20 | Pixels between cards. |
| Show Numbers | Toggle | Off | Card numbering in the export. |

- Options apply to the live preview and are saved with the project.
- Changing an option does not mutate card content.
- Values are validated and clamped to their ranges.

### 2.2 Card grid

- Fixed column count shown in the sketch (4 columns), with rows filling the panel. Make columns and card count configurable later.
- Each empty card shows a large `+` centered in a rounded rectangle.
- Each filled card shows the media image, cropped to fit, plus the metadata title and year. The description stays hidden while collapsed.
- Cards are drop targets and click targets.

Collapsed card anatomy:

```
+------------------+
|                  |
|     [ image ]    |
|                  |
|  Title text      |
|  2024            |
+------------------+
```

Expanded card anatomy (grows in place):

```
+------------------+
|                  |
|     [ image ]    |
|                  |
|  Title text      |
|  2024            |
|------------------|
| Description text |
| wraps here       |
+------------------+
```

Expansion rules:

- Single click expands the card in place and pushes neighbors to reflow the grid.
- Single click on the expanded card collapses it.
- Only one card is expanded at a time.
- Expansion is not saved with the project.
- Animation and exact reflow behavior are TBD.

### 2.3 Card interactions

| Action | Result |
| --- | --- |
| Single click a filled card | Toggles expanded state to show or hide the description. |
| Double click a filled card | Opens the card editor for description, title override, and year override. |
| Click an empty card | Opens media picker or focuses the sidebar. TBD. |
| Drag media from results onto an empty card | Places the item, clears the carry state. |
| Drag media onto a filled card | Swaps carried item with the card item. |
| Drag a filled card onto an empty card | Moves the full content; the source cell clears. |
| Drag a filled card onto a filled card | Swaps the full contents of both cells, notes included. |
| Drop outside a card | Keeps carrying so the user can retry. A card drag simply stays put. |
| `Esc` while carrying | Cancels carry, restores previous state. |
| Delete widget on a filled card | Clears the card back to `+`. |

Click handling:

- A single click toggles expansion immediately on press, so the grid feels responsive.
- A double click opens the editor; the card briefly expands first, which reads as feedback rather than a glitch.

Visual states to define in code:

- Empty: dashed or muted `+` placeholder.
- Carrying: source item visually lifted, cursor shows the carried thumbnail.
- Valid drop target: card border highlights.
- Swap target: both cards highlight with a swap hint.
- Filled collapsed: image, title, and year, with hover overlay exposing the delete widget. No description.
- Expanded: card grows in place, description visible, accent border to mark the active card.
- Editing: card editor modal open over the grid.
- Missing metadata: title falls back to a placeholder and year is blank, both editable.
- Disabled: provider tab with missing credentials is dimmed.
- No results: empty message plus a prominent **Import image** button.
- Import error: inline message for an unsupported or unreadable file, no card created.

Implementation notes (M4, December 3, 2026): drag sources are result tiles and the carry strip; drags start after a press-and-move threshold and carry a thumbnail cursor; drop targets show a 2px amber border during drag hover; the carry is window state, shown in the status bar and in a sidebar carry strip that can be dragged again; a drop outside any card leaves the carry intact; `Esc` cancels; a drop on a filled card displaces its full content, notes included, into the carry.

Card rearrangement (added December 3, 2026, during M6 testing): filled cards are drag sources too. The payload carries the source cell index; a drop onto an empty cell moves the full content and clears the source, and a drop onto a filled cell swaps the two cards' full contents. Description, title override, and year override always transfer. Single clicks now fire on release so a press can become a drag; drops outside any card leave the card where it was.

Import flow:

1. Click **Import image**.
2. Pick a local image (PNG, JPG/JPEG, WebP, or GIF).
3. The image becomes a manual media item in the sidebar, ready to drag onto a card.
4. Invalid file: show a message and keep the previous sidebar state.

## 3. Card editor

- Opened by double clicking a filled card.
- Fields:
  - Description: multiline text, hidden on collapsed cards.
  - Title: single line, pre-filled from metadata. Editable when empty, missing, or manually imported.
  - Year: four digits or blank, pre-filled from metadata. Editable when empty, missing, or manually imported.
- Validation: year accepts blank or a 4-digit value. Invalid input shows an inline message and blocks save.
- Empty title falls back to the metadata title, then to the imported filename.
- Save and cancel actions. Save applies the description and any overrides to the card content.
- Layout: small modal over the grid, styled to match the dark theme.
- No description text appears on the collapsed card, only the title and year.

## 4. Settings dialog

From [settingsPopup.png](brainstorm/excalidraw/settingsPopup.png):

- File output directory: text field plus browse button.
- File format template: text field plus a `Popup launch` control in the sketch, interpreted as opening a token picker.
- Token buttons: `date`, `time`, `spacer`. Clicking inserts the token into the template.
- Preview list: shows the next few resolved filenames so the user sees the sequence.
- Presentation font: font family picker with a live sample. Applies to HTML, PDF, and PNG exports only, not the app UI.
- Font fallback: if the chosen font is unavailable at export time, fall back to the app default and show a notice. TBD.
- Save and cancel.

Implementation notes (M5, December 3, 2026): tokens insert as `{date}`, `{time}`, and `{spacer}` (expanding to `YYYY-MM-DD`, `HHMMSS`, and `_`); unknown tokens stay as written; an empty template resolves to `tierlist`; the preview shows the next three resolved names; collisions take `_1`, `_2`, ... capped at 100; settings persist to `~/.config/tierlist/settings.json` and reload on launch; projects save and load as versioned JSON through the Project menu.

Filename example:

```
tierlist_{date}_{time}
```

Resolves to something like `tierlist_2026-11-30_141500`. Exact token syntax TBD.

## 5. Export flow

From [exportPopup.png](brainstorm/excalidraw/exportPopup.png):

1. Format chooser: three large buttons, HTML, PDF, PNG. The sketch shows HTML as the smallest card but treats all three as peers.
2. File explorer popup: choose destination. If a desktop portal is detected, use it.
3. Resolve the directory name from the configured template.
4. For HTML: create the directory, write `index.html`, one page per card under `cards/`, `assets/style.css`, `assets/particles.js`, `assets/media/`, and `data.json`. Then open `index.html`.
5. For PDF or PNG: write a single file.
6. If no format is selected: show an error and return to the main app without writing anything.

HTML bundle:

```
<export-name>/
  index.html
  data.json
  cards/
    01-<slug>.html
    02-<slug>.html
  assets/
    style.css
    particles.js
    media/
      <hash>.jpg
```

Rules:

- All links are relative so the folder works offline from disk.
- Every media image is copied in, including manual imports.
- Missing or failed image downloads use a local placeholder.
- Provider attribution appears in the footer of `index.html` and detail pages.
- A failed export removes the partial directory.

States:

- Idle: format chooser hidden behind export action.
- Choosing: format highlighted.
- Locating: file explorer open, cancel returns to chooser.
- Writing: progress or busy cursor.
- Success: confirmation with an "open" affordance.
- Error: message with the reason, no partial file left behind.

## 6. Exported HTML theme

Theme source: a local webjar reference (`index.html`, `style.css`, `script.js`) with an amber-on-charcoal palette. Reuse the visual language only. Do not copy its services grid or page layout.

Palette:

| Token | Value | Use |
| --- | --- | --- |
| Background | `#1a1a1a` | Page background. |
| Surface | `#242424` | Cards and panels. |
| Surface hover | `#2a2a2a` | Card hover background. |
| Border | `#333` | Card and panel borders. |
| Text | `#e0e0e0` | Primary text. |
| Muted | `#888` | Descriptions, secondary text. |
| Faint | `#666` | Subtitle. |
| Accent | `#d79921` | Headings, links, hover borders, particles. |

Typography:

- Default stack: `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace`, matching the theme.
- The presentation font setting overrides the font family in the exported CSS. If it is missing, fall back to the default stack.

Cards:

- Surface `#242424`, 1px `#333` border, 8px radius.
- Hover: amber border, `#2a2a2a` background, short transition.
- Titles in `#e0e0e0`, descriptions in `#888`.
- No webjar layout, card icon rows, or service-host labels.

Particles:

- Full-viewport `canvas`, fixed, behind content, `pointer-events: none`.
- About 40 amber dots, radius 1.5 to 3.5 px, opacity 0.1 to 0.25.
- Slow drift with edge wrap, matching the theme's calm motion.
- Pure local JavaScript, no CDN.
- Respect `prefers-reduced-motion` by stopping the animation. TBD.

Offline behavior:

- No external fonts, scripts, or styles. Everything is local in the export folder.

## 7. Visual language

- Charcoal background (`#1a1a1a`) with light stroke outlines, as in the sketches.
- Amber accent (`#d79921`) for the active ribbon tab, drop highlight, hover borders, and primary actions.
- Rounded rectangles for cards, tabs, and dialogs.
- Sans-serif UI font, generous spacing, large touch targets for drag operations.
- Presentation font is separate and user-selected in settings. It affects exports only.
- Icons: `+`, gear, magnifier, delete, category icons. Prefer a consistent icon set. TBD.
- Ribbon sits above the sidebar content and reads as the primary navigation for the panel.

## 8. Assets

All reference images live in `docs/brainstorm/excalidraw/`. They are design references only and are not shipped in the app. The editable source is `thoughts-2026-09-17-2212.excalidraw`.

## 9. Open questions

- How an empty card click behaves (open picker vs no-op).
- Whether cards support tier row labels separate from the grid.
- Expansion animation and the exact reflow timing when neighbors shift.
- Single-click delay for distinguishing click from double click.
- Default presentation font and fallback behavior when a font is missing.
- Whether **Export** is a ribbon tab or a standing action.
- Background Type values beyond Color (image or gradient).
- Per-card page naming and ordering.
- Whether particles stop under `prefers-reduced-motion`.
- Whether the grid scrolls or the card count is capped to fit one screen.
- Export rendering approach for PDF and PNG.
- Portal detection method on Linux (XDG desktop portal vs Qt native dialog).
