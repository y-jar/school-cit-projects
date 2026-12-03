# Stage: quality pass (M7)

## USER
alright, M7 work show

## AI
Executed the M7 quality pass. [trimmed] repeated tool output where long.

- Test coverage: audited the existing suites (models, filenames, export selection, provider parsing, overrides, HTML bundle layout were already covered) and added `tests/test_provider_base.py` for `leading_year` and `tests/test_theme.py` locking every palette token to its design hex value.
- Offline completeness: added an asset-resolution test that walks `index.html` and every card page, resolves each relative `src` and `href`, and asserts the target exists. It immediately caught a real bug: card-page hero images used `assets/media/...` relative to the root, which 404'd inside `cards/`; the template now prefixes `../`.
- Keyboard accessibility: cards are focusable in grid order with an amber focus border; Enter or Space toggles expansion and Delete clears, covered by a UI smoke test.
- In-flight image download dedup: both the window (card images) and the sidebar panel (result tiles) track pending URLs so a refresh during a download no longer spawns duplicate workers, with dedup tests for each.
- Run script: added `run.sh` (nix-shell wrapper) and documented it in README; AGENTS structure map updated.
- Manual checklist: consolidated all by-hand checks into `docs/manual-checklist.md` and linked it from the docs index.
- Roadmap M7 is checked (the screenshot item stays open for the M8 preview page), AGENTS status updated, this log. Full suite: 195 passed; the app launches offscreen and on the desktop session.

## USER
yeah i noticed that bug when i looked. you may commit and look into it.

## AI
Committed the M7 pass as `tierlist: quality pass + offline fix + dedup + keyboard + run script`. Then audited every `src` and `href` across both templates: card pages resolve the hero image via `../assets/media/...` (the bug), the stylesheet via `../assets/style.css`, and the back link via `../index.html`; the index keeps root-relative paths; the card-page source link is an intentional external URL. The offline-completeness test asserts every local reference resolves, so the bug is fully fixed with no other instances.
