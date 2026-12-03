# Stage: media sidebar (M3)

## USER
you will need to aquire the keys to gather the required data. find out. i saw some other people impliment a similar thing so i know it is doable. these sites hold the image data. go all is approved

## AI
The approved M3 plan ran in full, plus a credentials investigation. [trimmed] repeated tool output where long.

Credentials research (verified against current provider pages):

- TMDB: free key from account Settings, API, desktop browser required, email must be verified; v4 read token preferred.
- Internet Archive: public search needs no credentials; verified live during this stage.
- IGDB: Twitch account with 2FA, register a Confidential application, redirect URL localhost, New Secret.
- last.fm: since December 1, 2026, key creation and data reads require a Pro subscription (announced November 18, 2026). Only scrobbling stays free. Either one month of Pro for the project window or a MusicBrainz swap; surfaced to the user as a decision and recorded in integrations.md section 1.1.
- Honest constraint stated up front: account creation needs the user's own email and terms acceptance, so the assistant cannot acquire the keys. A local `.env` (git-ignored) was created from `.env.example` for pasting keys.

Implementation:

- `providers/base.py` (protocol, `ProviderError`, throttle, year parsing), `providers/cache.py` (TTL JSON plus image storage), `tmdb.py`, `internet_archive.py`, `lastfm.py` (album.search decision, year blank), `igdb.py` (token flow, 4-per-second throttle), and a registry factory in `providers/__init__.py`.
- `services/media_search.py` (category dispatch; the UI never imports a provider), `services/images.py` (timed downloads), `services/media_import.py` (validation, hashed copy into the app assets directory, manual `MediaItem`).
- UI: `ribbon.py` (Add items, Options, disabled Export and Settings), `panels/add_items.py` (seven category tabs, search, results tiles, Import image, missing-credential and no-results states, generation guard), `panels/options.py` (title, show titles, width, height, background, gap, show numbers), `sidebar.py`, card number badges and options-driven rendering in `card.py`, and a rewritten `main_window.py` wiring the sidebar, the stopgap double-click placement, image fetch, and the heading. The temporary M2 size controls were absorbed by the Options panel.

The QThreadPool investigation: the first worker implementation used QRunnable plus QThreadPool, and results never reached the UI. A probe series isolated it: same-thread queued delivery works, Python `threading.Thread` posts and signals deliver correctly, but every event and signal emitted from a QThreadPool thread is dropped silently in this PySide6 6.12.1 environment (verified offscreen and on the real Wayland session). Workers were rewritten as daemon Python threads with queued signals, and the decision is recorded in architecture.md section 5.

A second bug found through the thread warnings: `CardGrid.refresh` queued the string "None" as an image URL for filled cards without images, spawning doomed workers; the guard now checks the URL is present.

Tests: recorded-fixture suites for all four providers (the Internet Archive fixture is a real recorded response), cache, search dispatch, import validation, worker delivery, and the expanded UI smoke set (search, placement, options wiring, custom tab). Internet Archive search was also verified live, returning 24 real items. Full suite: 97 passed, no warnings. The app launches offscreen and on the desktop session with the sidebar in place.

Docs synced: integrations (credentials section, Pro paywall, interface sketch updated to the category-aware signature, open question reframed), architecture (worker model resolved, module list, open decisions), product-spec (concurrency and last.fm endpoint questions resolved; paywall question added), roadmap (M3 checked with notes; new risk row), AGENTS status, README status, this log.
