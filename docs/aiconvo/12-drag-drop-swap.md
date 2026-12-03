# Stage: drag, drop, swap (M4)

## USER
note on images from tests dir, inside i will add images i take from the app as i test at my leasure. take note on what stage they are named for. you can commit them.

approve the pending plan too. go

## AI
Recorded the `images-from-tests/` convention in AGENTS.md (manual screenshots named for their stage, committed) and committed the author's existing screenshot with that note as its own commit. Then executed the approved M4 plan. [trimmed] repeated tool output where long.

- Models: `assign_content` places media with explicit description and overrides; `assign` wraps it, so notes survive drag flows.
- `ui/dragdrop.py`: custom MIME payload `application/x-tierlist-media` (JSON fields, `raw` excluded), encode/decode with corrupt-input handling, and a shared drag runner with a thumbnail cursor and centered hotspot.
- `CardWidget` accepts the MIME on drag enter and move with a 2px amber border while hovered, decodes on drop, and emits `item_dropped`; the grid relays it. Both empty and filled cards are targets.
- Result tiles and a new carry strip start drags after a press-and-move threshold (`QApplication.startDragDistance`). The M3 stopgap double-click placement was removed as planned; drags are now the only path from sidebar to grid.
- `MainWindow`: the carry is a full content snapshot (item, description, title override, year override). A drop on an empty card places the carried content and clears the carry. A drop on a filled card places the carried content and displaces the card's full content into the carry, so notes stay attached through swaps. `Esc` clears the carry through a window `QShortcut`. The status bar shows "Carrying: Title (drop on a card, Esc to cancel)", so a drop outside any card visibly keeps the carry; the sidebar carry strip can re-drag the displaced item.
- Tests: dragdrop roundtrips (unicode, local paths, raw exclusion, corrupt payloads, wrong MIME), `assign_content` preservation, drop wiring through emitted signals (place on empty, displace on filled, notes surviving a swap and a re-place), the Esc shortcut, carry strip visibility, status-bar tracking, and MIME acceptance on cards. One test adjustment: offscreen key events never reach the Qt shortcut system, so the Esc test finds the window's Esc `QShortcut` and fires its `activated` signal directly, verifying the wiring.
- Full suite: 113 passed. The app launches offscreen and on the desktop session.
- Docs: roadmap M4 checked with implementation notes, the M3 stopgap line updated, design.md visual-state implementation notes, AGENTS status, this log.

## USER
drag and drop works. handles works, esc works. applys well.

no notes.

commit

## AI
The author confirmed by hand: drags and drops work, the carry handles work, Esc works, and placement applies well, with nothing further to report. (Notes preservation through swaps is covered by the automated suite: the displaced card's description and overrides move into the carry and survive a re-place.) Committed the stage as `tierlist: drag + drop + swap + carry` after a final test run. Then presented the M5 settings and persistence plan for approval.
