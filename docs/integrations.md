# API Integrations

Status: Revised for the keyless pivot, December 2, 2026
Related: [product-spec.md](product-spec.md), [architecture.md](architecture.md)

The media sidebar pulls from five keyless providers. No accounts, logins, or API keys exist anywhere in the app. Each provider is wrapped in its own client module that returns the same `MediaItem` shape, so the UI never talks to a provider directly.

Details below were verified live during implementation; recorded response fixtures live under `tests/providers/fixtures/`.

## 1. Provider overview

| Provider | Category tabs | Auth | Notes |
| --- | --- | --- | --- |
| Cinemeta | Movies | none | The public Stremio metadata add-on; posters via MetaHub. Community run, no SLA. |
| TVmaze | TV | none | Official keyless API, CC BY-SA. At least 20 calls per 10 seconds per IP. |
| GameLegend | Games | none | Keyless discovery API; attribution required. |
| Internet Archive | Books, Archive | none | Broad keyless search across mediatypes. |
| MusicBrainz | Music | none | Release search; cover art via the Cover Art Archive. |

Pivot history: the app originally targeted TMDB (Movies, TV), IGDB (Games), and last.fm (Music). All three require account signups, and last.fm additionally moved its API behind a Pro paywall on December 1, 2026. On December 2, 2026 the app pivoted to fully keyless equivalents: Cinemeta, TVmaze, and GameLegend joined Internet Archive and MusicBrainz, and the TMDB, IGDB, and last.fm clients were removed. See [aiconvo/09-media-sidebar.md](aiconvo/09-media-sidebar.md), [aiconvo/10-musicbrainz-swap.md](aiconvo/10-musicbrainz-swap.md), and [aiconvo/11-keyless-pivot.md](aiconvo/11-keyless-pivot.md).

### 1.1 Credentials

None. No signups, no keys, no `.env` values. `.env.example` documents this and reserves the file for future optional settings.

## 2. Category mapping

| UI tab | Provider | Search concept |
| --- | --- | --- |
| Movies | Cinemeta | `catalog/movie/top/search={query}.json` |
| TV | TVmaze | `search/shows?q=` |
| Games | GameLegend | `/api/v1/games?q=` with limit and offset |
| Books | Internet Archive | `advancedsearch` restricted to texts |
| Music | MusicBrainz | `release` search, with cover art from the Cover Art Archive and placeholder fallback |
| Archive | Internet Archive | `advancedsearch` across mediatypes |
| Custom | none | Manual and imported items only. No provider search. |

Manual media entry accepts a local image (including GIF) and does not call any provider.

## 3. Provider details

### 3.1 Cinemeta

- Search: `https://v3-cinemeta.strem.io/catalog/movie/top/search={query}.json` with a percent-encoded query.
- Auth: none. Community Stremio add-on infrastructure without an SLA; the client sends a meaningful User-Agent and throttles to one request per 0.5 seconds.
- Posters: `https://images.metahub.space/poster/small/{imdb_id}/img`.
- Year: `releaseInfo`, parsed for the leading 4 digits; a range like `2008-2013` takes the start year.
- Paging: the addon search returns one page. Paging is TBD if it is ever needed.
- Attribution: movie metadata from Cinemeta; posters from MetaHub.

### 3.2 TVmaze

- Search: `https://api.tvmaze.com/search/shows?q={query}`, with fuzzy matching.
- Auth: none. Official public API licensed CC BY-SA; linking back to the show page satisfies attribution, and the item `page_url` does.
- Rate limit: at least 20 calls every 10 seconds per IP; the client throttles to one request per 0.6 seconds and a 429 degrades to a retryable message.
- Images: `show.image.original` or `medium` from the TVmaze CDN; hotlinking is permitted, and this app caches locally regardless.
- Year: `premiered`, parsed for the leading 4 digits.
- Attribution: TV data from TVmaze.

### 3.3 GameLegend

- Search: `https://www.gamelegend.com/api/v1/games?q={query}` with `limit` and page-based `offset`.
- Auth: none. Attribution required; every response embeds an `_attribution` object.
- Rate limit: 100 requests per minute per IP; the client throttles to one request per 0.7 seconds.
- Covers: `coverImageUrl`, served from the Steam CDN.
- Year: `releaseDate`, parsed for the leading 4 digits.
- Attribution: game data from GameLegend.

### 3.4 Internet Archive

- Search: `https://archive.org/advancedsearch.php` with `q`, `fl[]`, `rows`, `page`, `output=json`.
- Metadata: `https://archive.org/metadata/{identifier}`.
- Thumbnails: `https://archive.org/services/img/{identifier}`.
- Auth: public search needs no key.
- Mediatype filter examples: `texts`, `audio`, `movies`, `image`.
- Rate limits: not clearly published. Throttle requests and cache.
- Attribution: link back to the item page.

### 3.5 MusicBrainz

- Search: `https://musicbrainz.org/ws/2/release` with `query`, `fmt=json`, `limit`, and `offset`.
- Auth: none for public search. The terms require a meaningful `User-Agent` header, which the client sends.
- Rate limit: about one request per second; the client enforces a 1.1 second throttle and the first live probe showed the server can return busy messages, so failures surface as a retryable message.
- Cover art: `https://coverartarchive.org/release/{mbid}/front-250`. Not every release has art; a failed download falls back to the placeholder image.
- Year: the release `date` field, parsed for the leading four digits. Often missing, and blank is valid.
- Attribution: music data from MusicBrainz, cover art from the Cover Art Archive. Recheck the current license wording before wide sharing; TBD.

## 4. Shared client interface

Each provider module implements the same surface, for example:

```python
class MediaProvider:
    name: str
    categories: list[str]

    def is_configured(self) -> bool: ...
    def missing_credentials_message(self) -> str: ...
    def search(self, category: str, query: str, page: int = 1) -> list[MediaItem]: ...
```

The `category` argument exists because the Internet Archive serves two tabs; `details()` is deferred until a provider needs it.

Rules:

- Return a normalized `MediaItem` with id, provider, title, year, subtitle, image_url, page_url, media type, and raw payload.
- Never raise raw HTTP errors to the UI. Return a typed error result with a user-facing message.
- Timeouts on every request, with a sane default.
- No API keys in logs or error messages.

Year mapping:

| Provider | Field | Notes |
| --- | --- | --- |
| Cinemeta | `releaseInfo` | Take the leading 4 digits; ranges take the start year. |
| TVmaze | `premiered` | Take the leading 4 digits. |
| GameLegend | `releaseDate` | Take the leading 4 digits. |
| Internet Archive | `year`, else `date` | Parse the leading 4 digits. |
| MusicBrainz | `date` | Parse the leading 4 digits; often missing, and blank stays valid. |
| Manual import | none | Blank; the user can edit it. |

A missing year is valid. The card shows a blank year and double-click editing fills it.

## 5. Caching

- Cache search responses and image metadata on disk under a user cache directory.
- Key by provider, endpoint, query, and page.
- TTL: TBD per provider, start with 24 hours for search and longer for images.
- Cache is safe to delete; the app rebuilds it.
- Offline mode serves cached results and disables new searches with a clear message.

## 6. Failure and empty states

- Every provider is keyless, so no category can be blocked by missing credentials.
- Rate limited: show a retry message, back off, keep cached results usable.
- No results: show an empty state with a prompt to refine the query and a prominent **Import image** button.
- Image load failure: show a placeholder, keep the card usable.
- Provider outage: keep cached results, and keep **Import image** available as the offline fallback.

**Import image** is the universal fallback. It does not call any provider, so it must work with no credentials, no network, and an empty result set. The import path is defined in [architecture.md](architecture.md).

## 7. Exported media

HTML export must work offline, so exported pages never hotlink providers.

- For each card image, use the local cache when available; a missing image renders a styled placeholder block, so the bundle never hotlinks and never fails.
- Images are copied into `assets/media/` with hashed filenames, with the stable source mapping kept in `data.json`.
- Manual imports are copied into the same folder.
- Provider attribution appears in the footer of `index.html` and each card page.
- The bundle is written to a `.partial` staging folder and renamed into place; a failure removes the staging folder, never leaving a half-written bundle.
- The bundle contains no credentials or signed URLs.
- Rehosting rules vary by provider. Treat the export as personal use and verify terms before sharing widely. TBD.
- If a provider is offline at export time, the bundle still completes with placeholders.

## 8. Secrets

- No credentials exist anywhere in the app.
- `.env.example` documents that and reserves `.env` for future optional settings; `.env` stays git-ignored.
- If a secret is ever introduced, never log, print, commit, or export it.

## 9. Open questions

- Exact attribution strings and logo requirements for each provider.
- GameLegend longevity: it is a newer community service, so the one-file provider seam is the swap path if it goes dark.
- Whether MetaHub poster images may be cached long term.
- Whether Internet Archive search needs any key for the intended volume.
