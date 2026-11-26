# Stage 9: GUI fixes, dark theme, auto-category, and export

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Fix the popup focus issue, darken the GUI, add scored asset-type
  auto-detection with a chooser fallback, and add CSV and SQL export.
- Files allowed: `gui_app.py`, `convert_app.py`, `asset_core.py`,
  `export_inventory.py`, `generate_test_data.py`, `tests/`, `results.md`,
  `README.md`, `buildplan.md`, `ai.log/stg9.md`, `docs/deliverables/imgbin/`.
- Done when: the popups are hardened, the theme is dark, auto-category shows
  in stats, export writes CSV and SQL, and the full suite is green.

## Prompt 1

```text
edit the thoughts for the latest in results: "noticed some instability on button action for exiting, i seem to need to press space when wanting to see the pop up show up. bit weird to see. Looking around i cant seem to figure it out. but lets see what the model finds, it was probibly simple. This issue arises for all widgets that need a pop up.
side notes:
- also lets change the colors to something a bit more darker. the brightness is a bit hard to see
- lets also impliment an auto catagory thing. so it can pick up catagory types automatically incase files wernt spelled correctly when imported and then saved to an inventory(show in stats specifically what catagory was changed. and if not changed force user to edit and rename or confirm. add export feature for sql or other."
```

## AI Output

Asked four clarifying questions about the popup behavior, the desktop
environment, the unknown-file flow, and the export formats. Recorded the
answers in Prompt 2.

---------------------------------

## Prompt 2

```text
i click buttin to do function to edit or delete. but then it looks like it hangs, if it is just a Wayland compositer issue, i will ignore it i guess. but yeah i then press space and the pop up apears
(MangoWC)
(Chooser dialog)
(SQL + CSV)
```

```text
mmm this all looks alright, impliment go
```

## AI Output

Presented a 14-step plan for the v0.8 bundle: fill the v0.7 thoughts, add a
stage 9 log, harden every popup, apply a dark theme, add scored
auto-category detection with a chooser fallback and stats, add CSV and SQL
export, add a 13th near-miss fixture, extend the tests, run the suite, and
update the docs. Jar approved with "impliment go".

---------------------------------

## AI Output (implementation)

Implemented the v0.8 bundle. Filled the v0.7 Thoughts with Jar's verbatim
words. Hardened every popup (an `_prep_dialog` helper that lifts the root
and passes an explicit `parent=`, plus deferred `grab_set`/`focus_set` in
`AssetForm` and `CategoryChooser`). Applied a clam-based dark theme. Rewrote
`convert_app` signature detection to scored matching with a 0.5 threshold,
tracked `detected_types` in meta and `category_detected` in the report, and
added `detect_file_types`. Added a `CategoryChooser` dialog and an
"Auto-detected categories" stats section. Added `export_inventory.py` with
CSV and SQL export and two toolbar buttons. Added a 13th fixture
`lab_machines.csv`. Ran the full suite: 161 passed. Recaptured the dark
screenshot. Logged real output in `results.md`.

Command output (real):

```text
============================= 161 passed in 0.15s ==============================
```

---------------------------------
