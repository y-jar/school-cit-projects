# Stage: ribbon and HTML theme

## USER
other things:
- another options ribbonbar(might need to list all ribbon options; like additems(holds things like this[Image 1] below it when clicked it reveals) and Options will hold stuff like this [Image 2]) just inspo bu keep in mind.
- exporting html should make a dir, and export EVERYTHING needed for the list; media, html files, descriptions. and the html look should look like [webjar path redacted]/index.html theming(read other files in dir.) dont copy the actualy layought though, not wat is ment to look like, jsut the theme and partical etc..

plan

## AI
Read the webjar theme files: `index.html`, `style.css`, and `script.js`. Identified the amber-on-charcoal palette, card hover treatment, font stack, and drifting amber particle canvas.

Asked four questions: ribbon vs sidebar, width/height meaning, HTML export structure, and options scope.

## USER
- Ribbon: sidebar keeps a ribbon on top; categories show or swap when the top ribbon changes.
- Width/height: grid columns and rows.
- HTML structure: index plus per-card pages.
- Options scope: saved with the project.

## AI
Presented a 7-step docs-only plan for the spec, design, architecture, integrations, roadmap, README, and this log.

## USER
apply

## AI
Updated `docs/product-spec.md`: sidebar ribbon with Add items and Options tabs plus Export and Settings actions, presentation options (title, show titles, columns, rows, background, gap, numbers), HTML export as a self-contained directory with per-card pages and media, theme requirements, updated flow, acceptance criteria, and open questions.

Updated `docs/design.md`: ribbon wireframe and panel sections, Add items panel from the category image, Options panel table from the options image, HTML bundle layout, and the exported HTML theme with the webjar palette, typography, cards, particles, and offline rules.

Updated `docs/architecture.md`: ribbon and panel modules, `PresentationOptions` in `TierList`, HTML bundle module and layout, asset resolution, atomic directory write, theme resources, and tests.

Updated `docs/integrations.md`: export-time media resolution, hashed local copies, placeholder fallbacks, attribution, and secret hygiene. Fixed orphaned bullets in the shared client section.

Updated `docs/roadmap.md` M2, M3, M6, and M7, and the `README.md` feature list.
