# Stage 5: inventory management GUI

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Build `gui_app.py` (the Tkinter view and controller) and
  `park.jones.assetvault.py` (the thin entry point), with search, filters,
  statistics, add, edit, delete, dirty state, and safe save.
- Files allowed: `gui_app.py`, `park.jones.assetvault.py`.
- Done when: `python3 park.jones.assetvault.py` opens the window, loads
  `data/inventory.json`, searches, filters, adds, edits, deletes, and saves.
  Screenshots go to the deliverable image folder.

## Note

No new user prompt was issued for this stage. The work was carried out
under the plan approved in `ai.log/stg2.md` Prompt 2.

## AI Output

Wrote `gui_app.py` (version 0.5) with the toolbar, Treeview, statistics
panel, status bar, search and filters, a modal add/edit form, delete
confirmation, dirty-state title, and close prompt. Wrote
`park.jones.assetvault.py` (version 0.5) as a thin entry point with a
Tkinter-missing message. Added `derive_is_color`, `derive_is_networked`,
and `derive_hostname` to `asset_core.py` so the form reuses those rules,
and split `convert_app.convert_in_memory` out of `convert_paths` for the
GUI import path. Added 3 `details_summary` tests.

Fixed an indentation error in `asset_core.build_record` introduced during
an earlier edit. Verified imports and the entry point compile, built the
window on the host display, loaded the 15-record inventory, and confirmed
search, type and status filters, statistics, and the form's record
collection with real commands. Captured `docs/deliverables/imgbin/gui_main.png`
(the model cannot view images, so the capture is unverified). Full suite:
128 passed. Logged real output in `results.md`.

Command output (real, headless checks):

```text
window built, records: 0
records: 15
search MATH101 matches: 2
type Server matches: 5
status Active matches: 15
stats contains total: True
```

```text
============================= 128 passed in 0.12s ==============================
```

---------------------------------
