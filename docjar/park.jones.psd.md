# devdesk Program Development Specification

<!-- version: 1.0 -->

Course: CIT 244 Python II
Week: 8
Student: Park Jones
Project: devdesk
Spec version: v0.1
Date: 2026-10-21
Environment: NixOS, Nix shell, Python 3.13.15, Tkinter 8.6, requests, pytest

## 1. Purpose

devdesk is a desktop dashboard for daily use. It answers four questions at a
glance (what time is it, what is today, what is the weather for my zip code,
and what is my network identity), adds a quote for the day, and provides an
AI chat window so I can ask a question without opening a browser.

The app must use external APIs rather than reading every value locally. The
time and date come from a time API with a local clock fallback. Weather is
derived from a zip code through a geocoding API and a forecast API. The quote
and network widgets use separate public APIs. The chat window talks to an
external AI endpoint.

## 2. Description

The main window is a single Tkinter dashboard divided into cards:

- Clock and date card: current local time, date, and time zone, refreshed on
  an interval.
- Weather card: zip code entry, place name, current temperature, condition,
  daily high and low, and wind speed.
- Quote card: a short quote and its author.
- Network card: public IP address, city, region, country, and ISP.
- AI chat pane: scrollable transcript, an input box, a Send button, and a
  Clear button.

A status strip reports the last refresh time and any API error in plain
language. API calls run on worker threads so the window never freezes. All
network failures become messages in the affected card, never tracebacks.

The app remembers the last zip code and refresh settings in
`devdesk_settings.json` beside the entry script. The file is gitignored
because it is local runtime data.

## 3. Inputs

| Input | Source | Rules |
|-------|--------|-------|
| Zip code | Weather card entry | 5 digits for US zips, validated before a request |
| Chat message | Chat input box | Non-empty after trimming, maximum 2000 characters |
| Refresh settings | Settings JSON | Positive integer minutes, defaults apply when invalid |
| Time zone | Local system | Used for the time API request |
| AI endpoint | Environment | `DEVDESK_AI_URL`, `DEVDESK_AI_KEY`, `DEVDESK_AI_MODEL` override defaults |
| Window actions | User | Refresh buttons, Send, Clear, close |

Default runtime values:

| Setting | Default | Why |
|---------|---------|-----|
| `zip_code` | `90210` | A valid demo zip so the dashboard is useful on first launch |
| `weather_refresh_minutes` | `10` | Weather changes slowly; avoids API abuse |
| `quote_refresh_minutes` | `60` | One quote per hour is enough |
| `network_refresh_minutes` | `30` | Public IP rarely changes |
| `http_timeout_seconds` | `10` | Bounds a slow API call without hanging the UI |

## 4. Outputs

| Output | Destination | Format |
|--------|-------------|--------|
| Dashboard window | Screen | Tkinter widgets |
| Settings | `devdesk_settings.json` | JSON object |
| API errors | Status strip and affected card | Short human-readable text |
| Chat transcript | Chat pane | In-memory list of role and content messages |
| Test log | `results.md` | Tables from STANDARDS.md section 5 |
| Deliverable | `docjar/notebin/wk8/park.jones.devdeskwk8.md` and `.pdf` | Markdown and PDF |

Exit behavior: closing the window stops pending refresh timers, shuts down
the worker pool, and exits with status 0.

## 5. Data model

All snapshots are plain dataclasses or dictionaries with explicit fields, so
services can be tested without Tkinter.

### Settings

```text
Settings
  zip_code: str
  weather_refresh_minutes: int
  quote_refresh_minutes: int
  network_refresh_minutes: int
  http_timeout_seconds: int
```

### TimeDateSnapshot

```text
TimeDateSnapshot
  time_text: str          # HH:MM:SS
  date_text: str          # Weekday, Month DD, YYYY
  time_zone: str
  source: str             # "timeapi.io" or "local"
  fetched_at: datetime
```

### WeatherSnapshot

```text
WeatherSnapshot
  zip_code: str
  place_name: str
  state: str
  latitude: float
  longitude: float
  temperature_f: float
  condition: str          # mapped from the API weather code
  high_f: float
  low_f: float
  wind_mph: float
  source: str
  fetched_at: datetime
```

### QuoteSnapshot

```text
QuoteSnapshot
  text: str
  author: str
  source: str
  fetched_at: datetime
```

### NetworkSnapshot

```text
NetworkSnapshot
  ip_address: str
  city: str
  region: str
  country: str
  isp: str
  source: str
  fetched_at: datetime
```

### ChatMessage

```text
ChatMessage
  role: str               # "user" or "assistant"
  content: str
  created_at: datetime
```

Chat history stays in memory for v1. Persistence is a possible later feature,
not part of the first submission.

## 6. External APIs

| Purpose | Endpoint | Key | Notes |
|---------|----------|-----|-------|
| Time and date | `https://timeapi.io/api/Time/current/zone?timeZone=America/New_York` | None | Local clock fallback on failure |
| Zip geocoding | `https://api.zippopotam.us/us/{zip}` | None | Returns place name, state, latitude, longitude |
| Weather | `https://api.open-meteo.com/v1/forecast` | None | Current conditions plus daily high and low, Fahrenheit and mph |
| Quote | `https://dummyjson.com/quotes/random` | None | Returns quote text and author |
| Network | `https://ipwho.is/` | None | Public IP, city, region, country, ISP |
| AI chat | `https://text.pollinations.ai/openai` | None by default | OpenAI-compatible request; environment can override base URL, key, and model |

All requests send a short user agent and a timeout. The app never stores API
keys in the repository. Key material, if used, comes from the environment.

## 7. Architecture

Layering follows domain and services on the bottom, persistence next, then
controller, then the Tkinter view.

| Layer | Modules | Responsibility |
|-------|---------|----------------|
| Domain and services | `devdesk_api.py`, `devdesk_clock.py`, `devdesk_weather.py`, `devdesk_quote.py`, `devdesk_network.py`, `devdesk_chat.py` | Fetch, validate, and shape data; no Tkinter imports |
| Persistence | `devdesk_config.py` | Constants, environment overrides, settings load and save |
| Controller | `park.jones.devdesk.py` | Worker pool, queue, refresh scheduling, widget state |
| View | Tkinter widgets in `park.jones.devdesk.py` | Layout and user events only |

The entry file is named `park.jones.devdesk.py` to satisfy the filename
requirement. Supporting modules use the `devdesk_` prefix.

Threading model: the Tkinter main thread owns every widget. A
`ThreadPoolExecutor` runs API calls and posts results to a `queue.Queue`.
The main thread drains the queue with `after`. A stale response is ignored if
its request generation no longer matches the current one.

## 8. Failure handling

| Failure | Behavior |
|---------|----------|
| Invalid zip | Field message, no request |
| Unknown zip | Weather card says the zip was not found |
| HTTP error or timeout | Card keeps its last value and the status strip shows the reason |
| Malformed JSON | Treated as an API error, no crash |
| Time API down | Clock falls back to the local system clock and says so |
| Chat endpoint down | Assistant bubble reports that the AI is unavailable |
| Missing or invalid settings file | Defaults load, a warning goes to the status strip |
| Rapid refresh clicks | Previous result is discarded, one request per card at a time |

## 9. Test plan

Automated tests use pytest and mocked HTTP responses. The suite never makes a
live network call. Every service gets success, HTTP error, timeout, and
malformed payload cases.

| Category | Area | Representative tests |
|----------|------|----------------------|
| Unit | Config | Defaults load, valid save and reload, invalid JSON falls back, refresh values are clamped |
| Unit | Shared API | JSON helper returns data, non-200 raises `ApiError`, timeout raises `ApiError` |
| Unit | Clock | Parses timeapi.io payload, falls back to local clock on error |
| Unit | Weather | Valid zip resolves place and forecast, unknown zip raises a friendly error, bad payload raises `ApiError` |
| Unit | Quote | Parses quote and author, handles HTTP failure |
| Unit | Network | Parses IP, location, and ISP, handles HTTP failure |
| Unit | Chat | Sends message history, returns assistant text, rejects empty input, honors environment override |
| Manual | GUI | Launch, first paint, zip change, manual refresh, clear chat, send chat, offline mode, close cleanly |
| Manual | Visual | Screenshots of each widget and the chat exchange into `docjar/notebin/wk8/imgbin/` |

Entry and exit criteria: pytest passes 100 percent before each version is
logged. Manual checks are recorded in `results.md` with the exact command and
a short observation. Live API checks are recorded separately from mocked
tests so the two are never confused.

## 10. Deliverables

| File | Purpose |
|------|---------|
| `park.jones.devdesk.py` and `devdesk_*.py` | The app source with internal documentation |
| `docjar/park.jones.psd.md` | This specification |
| `docjar/notebin/wk8/park.jones.devdeskwk8.md` and `.pdf` | Main write-up and submission document |
| `docjar/notebin/wk8/prompts.md` | Chronological prompt and AI response log |
| `docjar/notebin/wk8/imgbin/` | Screenshots used by the write-up |
| `results.md` | Full life-cycle test log |
| `README.md` | Run commands, module map, version notes |

## 11. Version plan

| Version | Scope |
|---------|-------|
| v0.1 | Scaffold, environment, this specification, run-log skeleton, README stub |
| v0.2 | Services and automated unit tests |
| v0.3 | Tkinter dashboard and manual verification |
| v1.0 | Polish, full test pass, write-up, PDF export |

## 12. Open questions

- Should the chat transcript persist between launches, or stay in memory?
- Should the dashboard offer a light and dark theme, or one fixed theme?
- Should the clock use a fixed time zone or follow the system time zone?
