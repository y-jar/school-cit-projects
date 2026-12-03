# Stage: card presentation and font

## USER
add a feature in docs: option; font picked.

what it is: allows users to pick the font used in presentation. also we will need to adjust the grid and card description featureset aside from just the description. Description will not be visable in the grid, when user double clicks it will allow user to add description. on normal click will expand the card to show the description. on non expanded cards will show the card media, and the meta title pulled & year.(need to add a edit option on double click to edit incase it is empty/not found/imported manually.)

## AI
Asked three clarifying questions: font scope, expansion style, and double-click edit scope.

## USER
- Font scope: Exports only (Recommended)
- Expand style: Grow in place (Recommended)
- Edit scope: Description + title/year override (Recommended)

## AI
Presented a 7-step docs-only plan covering the product spec, design, architecture, integrations, roadmap, README, and this log.

## USER
alright go

## AI
Updated `docs/product-spec.md`: collapsed cards show media, title, and year; single click toggles in-place expansion; double click opens the editor; title/year overrides for missing or manual metadata; presentation font setting; updated flow and acceptance criteria.

Updated `docs/design.md`: collapsed and expanded card anatomy, grow-in-place rules, single vs double click handling, card editor fields and validation, font picker in settings, visual states, and open questions.

Updated `docs/architecture.md`: `MediaItem.year`, `Card.description`, `title_override`, `year_override`, swap semantics, click disambiguation timer, `presentation_font` setting, export font handling, and tests.

Updated `docs/integrations.md`: normalized `year` field and per-provider year mapping (TMDB, IGDB, Internet Archive, last.fm, manual).

Updated `docs/roadmap.md` M2, M5, M6, and M7 for the new card behavior, font picker, and tests. Updated the `README.md` feature list.
