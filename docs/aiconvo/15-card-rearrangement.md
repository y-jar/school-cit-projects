# Stage: card rearrangement (post-M4 gap found during M6 testing)

## USER
testing. but a thing i noticed. i dont think i planned in the drag funciton for moving around cards already assigned. like a user changes their mind and swapped cell 1 with cell 6 or empty cell 6. be sure to allow data to transfer.

## AI
Confirmed the gap was real: FR-10 through FR-14 only ever made the sidebar a drag source, so a placed card was stuck unless cleared and re-dragged. Implemented card-to-card rearrangement on the spot. [trimmed] repeated tool output where long.

- `models/project.py` gained `TierList.move`: transfers a filled card's full content (item, description, title override, year override) to an empty card and clears the source. The existing, tested `swap` now serves the filled-target case.
- `ui/dragdrop.py`: the payload now carries an optional source cell index (`DragPayload`, `encode_payload`, `decode_payload`), plus a shared `should_start_drag` threshold helper used by cards, result tiles, and the carry strip.
- `CardWidget` is now a drag source as well as a drop target. Press records the position; a move beyond the threshold starts a drag with the card's thumbnail and source index; a release without movement emits the click, so single-click expansion still feels instant while a press can become a drag. The drop handler routes by payload origin: no source index means a sidebar placement (the carry flow), a source index means a move or swap, emitted as `card_move_requested(source, target)`.
- `MainWindow._on_card_move` moves onto an empty cell or swaps onto a filled one, clears the expansion state, and refreshes through the single path. Dropping outside any card changes nothing: the card stays put, no data loss.
- Notes and overrides transfer in every direction: move, swap, and the existing carry displace-and-replace flow.
- Tests: payload roundtrips with and without a source index, threshold behavior, model move semantics (transfer and clear, guards for filled target, empty source, out-of-range), and UI wiring for swap with notes, move to an empty cell, same-cell no-op, and payload routing. Full suite: 173 passed; the app launches offscreen and on the desktop session.
- Docs: design.md interaction table and implementation notes, architecture.md section 6, product-spec FR-14a and the acceptance list, roadmap M4 gains the late-added line, AGENTS status, this log.

## USER
works good. commit. and present working cchanges.

## AI
The author confirmed both the export stage and card rearrangement work by hand. Committed the entangled M6 plus rearrangement changeset as one commit, `tierlist: export + card rearrangement`, after a final full-suite run, with stage logs 14 and 15 referenced in the body. Then presented a summary of the working changes included in the commit.
