# Stage: import image button

## USER
add a new button, Import image, to use as a card media if nothing is found via APIs.

## AI
Searched the docs for existing manual media references. Proposed a 5-step docs-only plan: product spec FR-8 series, design sidebar and states, integrations empty/error fallback, architecture import service, and roadmap M3 checklist. No code, no commits.

## USER
looks good

## AI
Updated `docs/product-spec.md` with the **Import image** button, supported image types, always-visible and no-results behavior, validation, manual marking, and persistence. Added an acceptance criterion.

Updated `docs/design.md` with the sidebar wireframe button, sidebar description, no-results and import-error states, and the import flow.

Updated `docs/integrations.md` so **Import image** is the universal offline and no-credential fallback.

Updated `docs/architecture.md` with `services/media_import.py`, `provider="manual"`, project-asset copy by default, validation, and typed errors.

Updated `docs/roadmap.md` M3 with the button and non-image manual entry items. Verified links and confirmed no em dashes.
