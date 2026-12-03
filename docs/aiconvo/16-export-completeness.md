# Stage: export completeness (pre-M7)

## USER
alright before m7 lets work on improving the format of export options.

the options should export the tierlist listing ALL information about all cards. description. and present statistics about the card media.

## USER
continue

## AI
Executed the export completeness pass across all three formats, with the scope stated up front: the full listing lives in HTML and PDF; PNG stays a visual replica with the statistics line, since an image crammed with every description would be unreadable. [trimmed] repeated tool output where long.

- `services/stats.py` (Qt-free, tested): `TierListStats` with filled, empty, and notes counts, per-source counts with display labels (Movies, TV, Games, Music, Archive, Manual), and the year span from display years including overrides; `describe` formats the display lines.
- HTML: `index.html` gained a statistics section and an all-cards table (number, title, year, source, description) linking each row to its card page; card pages gained a source line; `data.json` already carried the full data. Styles added for the stats grid and the listing table.
- Painter: the title band splits into title plus statistics line for both renderers; `draw_stats` draws an elided one-line summary; `wrap_text` and `draw_listing` render the full listing with word-wrapped descriptions, turning pages through a callback.
- PDF: page one keeps the grid replica plus the statistics line; listing pages follow, paginated via `QPdfWriter.newPage` (PySide6 keeps page control on the device, not the painter, found by the tests).
- PNG: the same statistics line under the title; the grid replica is unchanged.
- Tests: statistics collection and formatting, index statistics and listing content, card-page source line, PDF page counts (listing pages only when cards exist, single page for an empty grid), and text wrapping. Full suite: 185 passed.
- Live verification: one project exported in all three formats; the HTML statistics line and listing assertions passed, the PDF rendered two pages (grid plus listing), and the PNG decodes with the statistics line. The app launches offscreen and on the desktop session.
- Docs: architecture section 9 records the completeness rule, product-spec gains FR-22g and FR-22h plus acceptance lines, roadmap M6 gains the added line, README and AGENTS status updated, this log.

## USER
some exported cardnames get cut out. also apply description to be shown for cards that have it.

## AI
Diagnosed both against the code: the PDF and PNG grid replica draws each card title with a single, clipped `drawText` (so long names are cut), and no export drew a description on the grid cards themselves (it only appeared in the HTML table and on card pages). Presented a plan: wrap and elide titles in the painter, draw a word-wrapped description strip on cards that have one, shrinking the image only on those cards, and add a clamped note to the HTML grid card.

## USER
1. clamp works
2. yes the first, that is what i was leaning towards.
3. side tweak, adjust the default card ammount 4 cards width x 5 cards hight.
go

## AI
Implemented all three decisions. The painter elides the list title and wraps card titles with `fit_text` (caps to the lines that fit, eliding the joined remainder so truncation is always visible); noted cards draw a muted, word-wrapped description strip with the image shrunk to 0.44 of the card height, while note-free cards keep the larger image; the HTML grid card gains a note clamped to three lines via CSS line-clamp. The default grid became 4 columns by 5 rows. The first `fit_text` attempt elided only the boundary line, hiding later lines; fixed to elide the remainder. Tests: `fit_text` wrap and elide units, the HTML grid-note assertion, and the default-grid assertions updated from 5x5 to 4x5 across the model, project IO, and UI reset tests. Full suite: 188 passed. A live export of a long-titled, noted list confirmed the note clamp, the full title and description in the listing, a two-page PDF, and a decoding PNG; the app launches offscreen and on the desktop session.

## USER
commit

## AI
The author confirmed the export polish by hand. Committed as `tierlist: export card notes + wrapped titles + 4x5 default` after a final full-suite run. The commit also carried the author's own `.gitignore` addition (`tierlist.json`), left from testing, so the tree is clean. Then noted M7, the quality pass, as the next stage.
