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

## USER
bug fix before approval:
Bug found in the drag/carry flow: re-grabbing the carry strip silently discards the displaced card's notes/overrides before the drop happens.

Root cause: CarryStrip.mouseMoveEvent (in src/tierlist/ui/panels/add_items.py) emits a generic carry_started(item) signal when the user starts re-dragging it. That signal is wired through AddItemsPanel and Sidebar straight into MainWindow._on_carry_started, the same handler used for fresh picks from the sidebar search results:

def _on_carry_started(self, item: MediaItem) -> None:
"""Adopt a dragged item as the active carry, with fresh content."""
self._set_carry(CarriedContent(item=item))

This replaces the existing CarriedContent (which can be carrying a displaced card's description, title_override, year_override) with a bare, note-free one, before the user even drops it on the next card. So: fill a card, add a note, drop a different item onto it (displacing the original into the carry strip with its note intact), then drag the carry strip onto another card — the note is gone on arrival.

This contradicts docs/design.md's M4 note ("the carry strip allows re-dragging the displaced item") and FR-12 in product-spec.md, which implies displaced content should survive the round trip.

Confirmed with a repro driving the real signal path (seed card -> set note -> _on_carry_started(new item) -> item_dropped onto filled card -> _on_carry_started(displaced item, simulating the strip's own re-drag) -> item_dropped onto another card). Output:

After displacement -> carried item: The Matrix | notes: 'note A'
After re-grabbing carry strip -> notes: ''
Replanted card 5 description: ''

Also: test_displaced_notes_survive_replacement in tests/test_ui_smoke.py does not actually catch this, because it drives the second drop via item_dropped.emit(...) directly without re-calling _on_carry_started first, so it skips the exact path that triggers the bug. It's a green test that isn't testing what its name claims.

Suggested fix: make _on_carry_started a no-op when the item being carried is already the one in self._carried (same id), so a re-grab of the carry strip doesn't reset it:

def _on_carry_started(self, item: MediaItem) -> None:
"""Adopt a dragged item as the active carry, with fresh content."""
if self._carried is not None and self._carried.item.id == item.id:
return
self._set_carry(CarriedContent(item=item))

Then update the test to actually re-invoke _on_carry_started between the two drops so this can't regress silently again.

Secondary, lower-priority note: CardGrid/_fetch_card_image has no in-flight dedup — refreshing the grid while an image is still downloading (e.g. expanding/collapsing a card) spins up a new ImageWorker thread per refresh for the same URL. Not a correctness bug, just wasted requests. Worth a look when export/perf work starts.

## AI
Verified the report against the tree: `MainWindow._on_carry_started` (main_window.py:178) resets the carry unconditionally; the strip emits `carry_started` at add_items.py:170 before `run_drag`; and the then-current test dropped without re-invoking `_on_carry_started`, bypassing the exact path that destroys the notes. Noted that `_on_item_dropped` already preserves content when ids match, so the strip's emission was the sole culprit, and the controller-side guard also neutralizes any future source that re-emits a carried id. Plan approved, then:

- Applied the suggested fix: `_on_carry_started` is now a no-op when the incoming item id matches the active carry.
- Hardened `test_displaced_notes_survive_replacement` to drive the real re-grab path (`_on_carry_started(carried.item)` between the two drops) and to assert the re-grab leaves the carried content object untouched.
- Proved the regression lock both ways: with the guard temporarily stripped from the handler, the hardened test fails; with the fix restored, the full suite passes at 113 and the app launches offscreen and on the desktop.
- Docs: this log entry, plus the secondary finding recorded as an M7 checklist item (in-flight image download dedup), not fixed in this stage.

## USER
it seems to work and is fixed, another thing i noticed. clicking on a card is a bit delayed. can you find out why?

## AI
Diagnosed the delay as deliberate, not a performance bug: every card click waited on a 250 ms disambiguation timer (theme.py `CLICK_DELAY_MS`, started in `CardWidget.mousePressEvent`) so a double click could still be recognized before expanding. A minor secondary cost is the full grid rebuild on each toggle. Presented two options: A, lower the timer to 150 ms, conservative; B, remove the timer entirely and expand instantly on press, accepting a brief expansion flash before the double-click editor opens. Recommended B.

## USER
option b works. commit working changes. and then add change. commit. then present pending plan that was interuppted.

## AI
Committed the already-verified carry strip fix as its own commit, then implemented Option B: the click timer and its cancel logic were deleted; `mousePressEvent` emits `clicked` immediately, so expansion is instant; `mouseDoubleClickEvent` still opens the editor, with Qt delivering the second press as a `MouseButtonDblClick` event regardless of the grid rebuild between presses. `CLICK_DELAY_MS` was removed from the theme. The click tests now assert expansion immediately after the click with no wait, and the suite dropped from about 3 seconds to about 1.7 seconds. Architecture.md and design.md record the pivot from the 250 ms design and the reason. Human follow-up: confirm by hand that double click still opens the editor after the brief expand flash.
