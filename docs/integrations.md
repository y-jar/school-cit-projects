# API Integrations

Status: Draft
Related: [product-spec.md](product-spec.md), [architecture.md](architecture.md)

The media sidebar pulls from four providers. Each provider is wrapped in its own client module that returns the same `MediaItem` shape, so the UI never talks to a provider directly.

Details below reflect general API knowledge as of writing. Endpoints, auth flows, quotas, and attribution text must be rechecked against current provider docs during implementation and are marked TBD where unverified.

## 1. Provider overview

| Provider | Category tabs | Env var(s) | Auth | Notes |
| --- | --- | --- | --- | --- |
| last.fm | Music | `LASTFM_API_KEY` | API key on each request | Metadata and images for artists, albums, tracks. |
| Internet Archive | Books, audio, video, archive media | `INTERNET_ARCHIVE_S3_KEY`, `INTERNET_ARCHIVE_S3_SECRET` (optional) | None for public search | Broad archive search. Credentials only needed for restricted items or uploads, which are out of scope. |
| IGDB | Games | `IGDB_CLIENT_ID`, `IGDB_CLIENT_SECRET` | Twitch OAuth2 client credentials | Needs a Twitch developer application. Query language is Apicalypse. |
| The Movie Database (TMDB) | Movies, TV | `TMDB_API_KEY` or `TMDB_READ_TOKEN` | API key or v4 bearer token | Metadata and poster images. Attribution required. |

## 2. Category mapping

| UI tab | Provider | Search concept |
| --- | --- | --- |
| Movies | TMDB | `search/movie` |
| TV | TMDB | `search/tv` |
| Games | IGDB | `games` with a name search |
| Books | Internet Archive | `advancedsearch` restricted to texts |
| Music | last.fm | artist, album, or track search |
| Archive | Internet Archive | `advancedsearch` across mediatypes |
| Custom | none | Manual and imported items only. No provider search. |

Manual media entry accepts a local image (including GIF), video, or other file and does not call any provider.

## 3. Provider details

### 3.1 last.fm

- Base endpoint: `https://ws.audioscrobbler.com/2.0/`.
- Auth: `api_key` query parameter on every call.
- Useful methods: `artist.search`, `album.search`, `track.search`, plus `*.getInfo` for details.
- Images: album and artist images are returned in several sizes. Availability is inconsistent, so a placeholder image is required.
- Response format: JSON via `format=json`.
- Rate limits: TBD, recheck current terms. Cache aggressively.
- Attribution: show last.fm branding where their data appears.

### 3.2 Internet Archive

- Search: `https://archive.org/advancedsearch.php` with `q`, `fl[]`, `rows`, `page`, `output=json`.
- Metadata: `https://archive.org/metadata/{identifier}`.
- Thumbnails: `https://archive.org/services/img/{identifier}`.
- Auth: public search needs no key.
- Mediatype filter examples: `texts`, `audio`, `movies`, `image`.
- Rate limits: not clearly published. Throttle requests and cache.
- Attribution: link back to the item page.

### 3.3 IGDB

- Token: POST to `https://id.twitch.tv/oauth2/token` with `client_id`, `client_secret`, `grant_type=client_credentials`.
- API: POST `https://api.igdb.com/v4/games` with `Client-ID` and `Authorization: Bearer <token>` headers. Body uses Apicalypse syntax.
- Images: `https://images.igdb.com/igdb/image/upload/t_cover_big/{image_id}.jpg` (verify size names).
- Rate limit: 4 requests per second is the commonly documented limit. Enforce a client-side throttle.
- Token lifetime: cache the token and refresh before expiry.
- Attribution: follow current IGDB and Twitch terms.

### 3.4 The Movie Database (TMDB)

- Base endpoint: `https://api.themoviedb.org/3/`.
- Auth: `api_key` parameter, or `Authorization: Bearer` with a v4 read token. Support both, prefer the token.
- Endpoints: `search/movie`, `search/tv`, `movie/{id}`, `tv/{id}`, `configuration` for image base URLs.
- Images: `https://image.tmdb.org/t/p/{size}{path}` (sizes like `w500`).
- Rate limit: commonly described as around 50 requests per second, not guaranteed. Cache and throttle.
- Attribution: display "This product uses the TMDB API but is not endorsed or certified by TMDB."
- Region and language: default to `en-US`, make configurable later. TBD.

## 4. Shared client interface

Each provider module implements the same surface, for example:

```python
class MediaProvider:
    name: str
    categories: list[str]

    def search(self, query: str, page: int = 1) -> list[MediaItem]: ...
    def details(self, item_id: str) -> MediaItem | None: ...
```

Rules:

- Return a normalized `MediaItem` with id, provider, title, year, subtitle, image_url, page_url, media type, and raw payload.
- Never raise raw HTTP errors to the UI. Return a typed error result with a user-facing message.
- Timeouts on every request, with a sane default.
- No API keys in logs or error messages.

Year mapping:

| Provider | Field | Notes |
| --- | --- | --- |
| TMDB | `release_date` (movie), `first_air_date` (TV) | Take the leading 4 digits. |
| IGDB | `first_release_date` | Unix timestamp, convert to year. |
| Internet Archive | `year`, else `date` | Parse the leading 4 digits. |
| last.fm | none reliable | Leave blank; the user can edit it. |
| Manual import | none | Blank; the user can edit it. |

A missing year is valid. The card shows a blank year and double-click editing fills it.

## 5. Caching

- Cache search responses and image metadata on disk under a user cache directory.
- Key by provider, endpoint, query, and page.
- TTL: TBD per provider, start with 24 hours for search and longer for images.
- Cache is safe to delete; the app rebuilds it.
- Offline mode serves cached results and disables new searches with a clear message.

## 6. Failure and empty states

- Missing credentials: disable that tab, show which env var is missing. The **Import image** button stays available.
- Rate limited: show a retry message, back off, keep cached results usable.
- No results: show an empty state with a prompt to refine the query and a prominent **Import image** button.
- Image load failure: show a placeholder, keep the card usable.
- Provider outage: keep cached results, and keep **Import image** available as the offline fallback.

**Import image** is the universal fallback. It does not call any provider, so it must work with no credentials, no network, and an empty result set. The import path is defined in [architecture.md](architecture.md).

## 7. Exported media

HTML export must work offline, so exported pages never hotlink providers.

- For each card image, use the local cache when available, otherwise download once, otherwise copy the placeholder.
- Copy images into `assets/media/` with sanitized, hashed filenames. Keep a stable mapping in `data.json`.
- Manual imports are copied into the same folder.
- Include provider attribution in the footer of `index.html` and each card page.
- Do not include API keys, signed URLs, or tokens in the bundle.
- Rehosting rules vary by provider. Treat the export as personal use and verify terms before sharing widely. TBD.
- If a provider is offline at export time, the bundle still completes with placeholders.

## 8. Secrets

- All keys live in `.env` locally, mirrored by `.env.example` with placeholders.
- `.env` is git-ignored. Never log, print, or export keys.
- Settings that record credentials must be excluded from shared exports and docs.

## 9. Open questions

- Whether last.fm alone is enough for music images, or a fallback provider is needed.
- Exact attribution strings and logo requirements for each provider.
- Whether IGDB requires additional Twitch app review for non-commercial use.
- TMDB image caching rules and whether posters may be stored locally long term.
- Whether Internet Archive search needs any key for the intended volume.
