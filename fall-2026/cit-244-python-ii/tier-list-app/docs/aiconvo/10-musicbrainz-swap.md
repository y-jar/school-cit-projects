# Stage: MusicBrainz swap (M3 follow-up)

## USER
1. we can swap.
2. lets leave it for now.

## AI
Acted on both decisions from the M3 report. Decision 1 approved swapping the Music category from last.fm to MusicBrainz; decision 2 left manual media entry for non-image files deferred (TBD scope, per FR-8c), so no work was done there.

The swap:

- Recorded a real MusicBrainz response as the test fixture. The first live request returned a "web server is currently busy" message, confirming the need for a polite throttle; the retry succeeded and the recorded payload shaped the parser.
- New `providers/musicbrainz.py`: release search at `ws/2/release`, no credentials, a meaningful User-Agent, a 1.1 second client throttle, years from the release `date`, artist names from `artist-credit`, page URLs at `musicbrainz.org/release/{mbid}`, and cover art URLs at `coverartarchive.org/release/{mbid}/front-250` with placeholder fallback.
- `providers/__init__.py` and `services/media_search.py` now register and dispatch `musicbrainz` for Music. The last.fm provider module, its tests, and its fixture were deleted rather than left as dead code; the aiconvo history and the roadmap notes preserve the record.
- `.env.example` and the local git-ignored `.env` had the `LASTFM_API_KEY` placeholder removed (only the empty placeholder line was touched, never reading or printing file contents).
- Tests: `tests/providers/test_musicbrainz.py` (six tests, recorded fixture plus synthetic edge cases). Full suite: 99 passed.
- Verified live through the service layer: "kind of blue" returned 24 releases, and the Cover Art Archive front-250 URL responds with a redirect that the image worker follows.
- Docs synced: integrations (provider table, credentials, category mapping, section 3.1, year mapping, open questions, plus a swap-history note), product-spec (provider table, paywall question resolved), architecture (module list), roadmap (M3 note, risk row closed), README (stack and status), AGENTS status, and this log.
