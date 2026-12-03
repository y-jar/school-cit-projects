# Stage: keyless pivot (M3 follow-up)

## USER
we need full auto handling. we need to pivot. do some research

## AI
Researched whether the credentialed providers could be made fully automatic. Findings, verified against live endpoints:

- IGDB's OAuth token was already handled automatically by the app, but the Twitch client credentials themselves require an account signup with 2FA.
- TMDB has no anonymous or auto-issued path at all; its key is bound to a TMDB account.
- Keyless alternatives exist and were probed live: Cinemeta (Stremio's public movie metadata add-on, posters via MetaHub), TVmaze (official keyless TV API, CC BY-SA, at least 20 calls per 10 seconds), and for games GameLegend (text search with covers and release dates). FreeToGame was rejected (no search endpoint, free-to-play catalog only) and Steam storesearch was rejected (no years in results).
- The honest caveat was stated: Cinemeta and GameLegend are community-run without an SLA, unlike the official TVmaze, Internet Archive, and MusicBrainz.

Presented a pivot plan with layered dispatch (keyless defaults plus optional TMDB/IGDB upgrades).

## USER
the original sites require login to get api. i dont wish to. lets just get the free equivelent.

## AI
The user chose the pure-keyless pivot: drop the login-gated providers entirely. [trimmed] repeated tool output where long.

- Recorded three live fixtures: Cinemeta movie search for "matrix", TVmaze search for "breaking bad", and GameLegend search for "hollow knight".
- New providers: `cinemeta.py` (search via the addon's `search={query}.json` path, years from `releaseInfo` ranges, posters via MetaHub), `tvmaze.py` (`search/shows?q=`, years from `premiered`, images from the show record), `gamelegend.py` (`/api/v1/games?q=` with limit and offset, years from `releaseDate`, `coverImageUrl`). All keyless, throttled, cached, with meaningful User-Agents.
- Removed the login-gated providers: `tmdb.py`, `igdb.py`, their tests, and their fixtures. The registry now builds five keyless providers and reads no environment variables.
- Dispatch remapped: Movies to Cinemeta, TV to TVmaze, Games to GameLegend; Books, Archive, Music unchanged.
- Credential machinery removed end to end: `python-dotenv` dropped from `pyproject.toml` and uninstalled, `config.load_env` deleted, `app.py` no longer loads an environment file, `uv.lock` refreshed, and the local `.env` (which held only empty placeholders, verified without reading its contents) was deleted. `.env.example` now documents that no credentials are required.
- Tests: three new recorded-fixture suites (two test-expectation bugs found and fixed during the run: the Cinemeta addon uses `search=` rather than a slash in the path, and httpx keeps percent-encoding in `raw_path`, not `path`). Full suite: 101 passed.
- Live proof through the service layer with zero credentials: Movies returned Alien (1979) from Cinemeta, TV returned Severance (2022) from TVmaze, Games returned Celeste (2018) from GameLegend, and Books, Music, and Archive returned full pages from Internet Archive and MusicBrainz. The app launches offscreen and on the desktop session.
- Docs synced: integrations.md rewritten for the keyless pivot (five providers, pivot history, per-source details and throttles, year mapping, failure states, secrets section, new open questions about GameLegend longevity and MetaHub caching), product-spec (provider table, requirements, acceptance wording), architecture (module list, provider layer, settings, dependency table without dotenv), roadmap (M3 note, risk row for community sources replacing the credential risk), README (status, stack), AGENTS (secrets section, status line), and the docs index.

## USER
Test seems to run clean. commit. ill review code a bit later. lets head onto the next stage.

## AI
The user confirmed the suite passes on their machine. Committed the whole M3-to-pivot changeset as one commit: the tree only runs as the final keyless state, so splitting would require fabricating intermediate states. The commit message follows the repo convention and lists the sidebar, the keyless providers, the import path, and the options panel. An untracked `images-from-tests/` screenshot of the user's own was left out of the commit. Then presented the M4 drag-and-drop stage plan for approval.
