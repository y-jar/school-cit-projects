# devdesk: CIT 244 Week 8 Project

<!-- version: 1.1 -->

| Field | Value |
|-------|-------|
| Course | CIT 244 Python II |
| Week | 8 |
| Student | Park Jones |
| Project | devdesk desktop dashboard |
| Versions covered | v0.1 scaffold, v0.2 services, v0.3 dashboard |
| Date | 2026-10-21 |
| Environment | NixOS, Nix shell, Python 3.13.15, Tkinter 8.6, requests 2.33.1, pytest 9.0.3 |
| Entry point | `python3 park.jones.devdesk.py` |

## Table of Contents

1. [Overview](#overview)
2. [Code Review](#code-review)
3. [Thoughts and Prompt Timeline](#thoughts-and-prompt-timeline)
4. [Screenshots and Testing](#screenshots-and-testing)
5. [Test Results Summary](#test-results-summary)
6. [Limitations and Reflection](#limitations-and-reflection)
7. [Appendix](#appendix)

## Overview

devdesk is a desktop dashboard that answers a small set of daily questions in
one window: what time is it, what is the date, what is the weather for my zip
code, what is my public network identity, and what is today's quote. It also
includes an AI chat pane so a quick question does not require a browser tab.

The app uses external APIs for every live value except the local clock
fallback. Weather comes from a zip code lookup plus a forecast API. The quote
and network cards use their own public APIs. The chat pane speaks to an
OpenAI-compatible endpoint, with Pollinations as the keyless default.

This round moved from an empty repository to a working dashboard:

- v0.1 built the Nix environment, ignore rules, program development
  specification, test log, README, and prompt log.
- v0.2 built the service layer and 37 mocked pytest tests.
- v0.3 built the Tkinter dashboard, worker queue, zip validation, settings
  persistence, and live chat.

The automated test count moved from 0 to 37. The first v0.2 run was 34/37;
three real defects were fixed and the suite now passes 100 percent. Manual GUI
checks cover launch, paint, zip validation, zip update, chat, settings, and
clean close.

## Code Review

### 1. Environment and scaffold

`shell.nix` defines one Python 3.13.15 environment with `requests`, `pytest`,
and `tkinter`, so the app and the tests import the same interpreter. The
ambient Python had `requests` but no `pytest` and no `_tkinter`, which is why
the Nix shell is the supported entry point. The shell also provides `pandoc`,
`typst`, and DejaVu fonts for the PDF export.

`.gitignore` covers Python caches, test caches, virtual environments, the
local `devdesk_settings.json`, and secret files. Runtime settings are never
tracked.

### 2. Configuration and settings persistence

`devdesk_config.py` owns every constant and the settings model.

- `Settings` is a frozen dataclass with zip code, three refresh intervals, and
  the HTTP timeout `[devdesk_config.py:45]`.
- `Settings.normalized` rejects a bad zip, clamps refresh intervals to 1 to
  1440 minutes, and clamps the timeout to 1 to 60 seconds.
- `load_settings` returns a `SettingsLoad` with defaults and a warning when the
  JSON file is missing, corrupt, or not an object `[devdesk_config.py:124]`.
- `save_settings` writes a temporary file and replaces the target, so a crash
  cannot leave half a settings file `[devdesk_config.py:151]`.
- `ai_config_from_env` reads `DEVDESK_AI_URL`, `DEVDESK_AI_KEY`, and
  `DEVDESK_AI_MODEL`, with a keyless Pollinations default
  `[devdesk_config.py:163]`.

The zip normalization is intentionally strict: a five digit US zip or the
default. That keeps a typo from becoming a request.

### 3. Shared HTTP layer

`devdesk_api.py` centralizes request behavior.

- `ApiError` carries a message and an optional HTTP status
  `[devdesk_api.py:27]`.
- `get_json` and `post_json` apply the user agent, accept header, timeout, and
  a caller supplied session `[devdesk_api.py:35]`, `[devdesk_api.py:61]`.
- `_decode` rejects a JSON response that is not an object
  `[devdesk_api.py:108]`.
- `_request_error` turns HTTP failures and timeouts into readable messages
  `[devdesk_api.py:116]`.

Every service calls this layer, so error text stays consistent and tests can
inject a fake session.

### 4. Clock and date

`devdesk_clock.py` calls timeapi.io with the configured time zone
`[devdesk_clock.py:41]`. The payload is validated by constructing a
`datetime`, which catches impossible dates such as month 13. If the API
fails, the service returns a local-clock snapshot with `source="local"`
`[devdesk_clock.py:92]`. The dashboard shows the source so the fallback is
visible rather than silent.

The dashboard computes a clock offset from the API snapshot and applies it to
the local clock every second `[park.jones.devdesk.py:756]`. That avoids a
frozen clock between API syncs while still displaying API-corrected time. The
sync runs every five minutes.

### 5. Weather by zip code

`devdesk_weather.py` uses two APIs in sequence.

- `geocode_zip` validates the zip, calls zippopotam.us, and returns place,
  state, latitude, and longitude `[devdesk_weather.py:90]`.
- `fetch_weather` calls Open-Meteo with Fahrenheit, mph, automatic time zone,
  and one forecast day `[devdesk_weather.py:138]`.
- `describe_weather_code` maps WMO codes to short labels and reports unknown
  codes instead of guessing `[devdesk_weather.py:200]`.

An unknown zip becomes "Zip code 00000 was not found." rather than a raw 404.
Missing forecast fields become an `ApiError`, and the card keeps its previous
values.

### 6. Quote and network cards

`devdesk_quote.py` fetches a random quote from dummyjson and rejects an empty
quote `[devdesk_quote.py:36]`. `devdesk_network.py` fetches public IP, city,
region, country, and ISP from ipwho.is `[devdesk_network.py:40]`. Both use the
shared HTTP layer and raise `ApiError` on failure.

These are the two extra widgets beyond the assignment minimum. The quote is
useful for a daily dashboard, and the network card answers a common question
without opening a terminal.

### 7. AI chat

`devdesk_chat.py` sends an OpenAI-compatible conversation.

- `ChatMessage` holds role, content, and a timestamp `[devdesk_chat.py:34]`.
- `fetch_reply` validates that the last message is from the user and is not
  empty or over 2000 characters `[devdesk_chat.py:42]`.
- The request contains the full history, the configured model, and a bearer
  token only when an API key is present.
- The assistant text is pulled from `choices[0].message.content`; an empty
  reply is treated as an error.

The chat pane keeps history in memory, disables Send while a request is
pending, and appends errors as visible messages instead of crashing.

### 8. Dashboard and threading

`park.jones.devdesk.py` is the entry point and view/controller.

- `DevDeskApp` owns the settings, AI config, worker pool, event queue, and
  transcript `[park.jones.devdesk.py:77]`.
- `_submit` increments a generation number and sends the operation to a
  `ThreadPoolExecutor` `[park.jones.devdesk.py:640]`.
- `_poll_events` drains finished work on the Tk thread every 150 ms and drops
  stale generations `[park.jones.devdesk.py:670]`.
- `_apply_result` updates the matching card `[park.jones.devdesk.py:686]`.
- `_apply_zip` validates input, saves the new zip, and requests weather
  `[park.jones.devdesk.py:622]`.
- `close` saves settings, shuts the executor down, and destroys the window
  `[park.jones.devdesk.py:855]`.

The refresh timers are separate loops for clock, weather, quote, and network.
The clock tick has exactly one owner, which matters because calling a
self-rescheduling method from a sync handler would add a second loop.

### 9. Defects found and fixed

The first v0.2 pytest run was 34/37. The three failures were real service
defects:

1. `post_json` did not set `Content-Type: application/json` explicitly. Fixed
   in `[devdesk_api.py:61]`.
2. `fetch_quote` dropped the HTTP status when wrapping an error. Fixed by
   passing `status_code=error.status_code`.
3. `fetch_weather` dropped the status on the friendly unknown-zip path. Fixed
   by preserving 404 and wrapping other lookups with the original status.

During v0.3 review, `_apply_result` called `_tick_clock`, which rescheduled
itself. That would add a new one-second clock loop after every five minute
sync. The fix split label refresh into `_update_clock_labels`
`[park.jones.devdesk.py:748]`, and the timer now has one owner.

## Thoughts and Prompt Timeline

The full prompt and response log is in `prompts.md`. This section is a short
timeline and the reflections Park wrote for v0.3.

### 1. Exploration and baseline

Prompt: inspect the repository, verify the baseline, plan, then begin.

Finding: the repository had standards and documentation but no app, tests,
`docjar/` tree, or `.gitignore`. The ambient Python lacked pytest and
Tkinter. The `shell.nix` template still referenced week 6 MySQL and week 7
Flask.

### 2. Design decisions

Prompt: confirm the order and stack.

Decisions: scaffold and PSD first, Tkinter, Pollinations with environment
override, modular code with a named entry file, and quote plus network as the
extra widgets.

### 3. Service layer

Prompt: "this works. go."

The service modules landed first. Mocked tests covered success, HTTP errors,
timeouts, malformed payloads, empty input, and settings corruption. The first
run found three defects, all fixed before the version was accepted.

### 4. Dashboard

The Tkinter dashboard landed next. It uses a worker pool and a queue, saves
settings, validates zips, and shows API errors in the status strip.

### Reflections (Jar) - v0.3

- privacy leak. might not be ideal for a portfolio
- the prompt log needs to be added every time i state a prompt to the model but the model is being weird again.
- the clock seems to always request America/New_York from the API reguardless of local. might need to tweak or ask about. 
- (kinda a personal prefrence) but shell.nix's test alias still shadows the posix test builtin name. kinda harmless but not standard.
- had to delete notesjar/wk8 as the model just made a new dir for all the deliverables. kinda annoying instead of using the dir i set up but i did kinda do that to myself. i was working on other things and didnt notice me not being attentive. 
- AGAIN PRVIVAVCY leak, is kinda bad. we cant have that.
- ill need to make a very well formated prompt for the model so it doesnt goof up this time.

## Screenshots and Testing

Screenshots were retaken on 2026-10-21 around 23:37 with sample network data
so the public IP, city, and ISP are not published. The clock, weather, quote,
and chat values are live.

### Screenshot 1: dashboard at launch

![devdesk dashboard with clock, weather, quote, sample network, and chat](imgbin/devdesk-v0.3-dashboard.png)

The clock shows the API-synced time and the America/New_York zone. Weather
shows Beverly Hills, CA for zip 90210, 63 F, overcast, with high, low, and
wind. The quote card shows a live quote and author. The network card shows
documentation-safe sample data: 203.0.113.42, Sample City, Sample State,
United States, and Example ISP. The chat card is ready for input.

### Screenshot 2: live chat exchange

![devdesk chat with a question and an assistant reply](imgbin/devdesk-v0.3-chat.png)

The question "What is a REST API in one sentence?" was sent through the live
chat pane. The assistant replied with a definition mentioning HTTP, standard
verbs, CRUD, and resource URLs. The dashboard cards kept their values while
the request ran, which shows the worker queue did not block the window.

### Manual checks

The manual checks ran on the same session:

- `python3 park.jones.devdesk.py --smoke-test` built the window and exited 0.
- `abc` in the zip field showed "Enter a five digit US zip code." and made no
  request.
- `10001` resolved to New York City, NY, 51 F, Overcast.
- Closing the app wrote `devdesk_settings.json` with zip `10001`, and the
  next load read it back.
- The chat reply arrived and the status strip said "AI replied."
- The window closed cleanly and the executor shut down.

## Test Results Summary

| Category | Area | Tests | Result |
|----------|------|-------|--------|
| Automated | Config | 9 | Pass |
| Automated | Shared API | 6 | Pass |
| Automated | Clock | 4 | Pass |
| Automated | Weather | 6 | Pass |
| Automated | Quote | 3 | Pass |
| Automated | Network | 3 | Pass |
| Automated | Chat | 6 | Pass |
| Automated total | Mocked services | 37 | 37/37 pass |
| Manual | Launch and close | 1 | Pass |
| Manual | Card paint | 1 | Pass |
| Manual | Zip validation | 1 | Pass |
| Manual | Zip update | 1 | Pass |
| Manual | Chat exchange | 1 | Pass |
| Manual | Settings persistence | 1 | Pass |
| Manual total | GUI | 6 | 6/6 pass |

Runner: `nix-shell --run "python3 -m pytest -v"`

The automated suite never calls a live API. A separate live smoke run did
call the real services and passed. The two are reported separately so a
mocked pass is never presented as a live pass.

## Limitations and Reflection

### What worked

The layered design held up. The services are small, return frozen dataclasses,
and raise one error type. The view has no business logic beyond formatting and
scheduling. The queue and generation numbers kept the UI responsive and made
stale responses harmless.

The Nix environment removed the Tkinter and pytest mismatch in one step. The
screenshots show every card populated, with sample network data in place of the
public IP and location, and the chat pane completed a real exchange.

### Limitations

- The app depends on free public APIs. Rate limits and outages are out of my
  control. The status strip reports failures, but a card cannot refresh while
  its API is down.
- The clock always requests the `America/New_York` zone from timeapi.io. It
  only falls back to the real local system zone if that API call fails, so the
  displayed zone label can change with network conditions instead of
  reflecting the user's actual location.
- Chat history is in memory only. Closing the app clears the transcript.
- The automated suite covers services, not Tkinter. GUI behavior is verified
  manually with screenshots.
- The layout is a fixed two-column dashboard. It resizes, but it does not
  rearrange cards for narrow windows.
- The AI provider can change behavior or rate limits. The environment override
  exists so the app is not locked to one provider.

### AI and model log

The work was done in the opencode CLI with the model
`opencode/deepseek-v4.1-flash-free`. The assistant read the repository
standards, probed the APIs with live requests, wrote the scaffold, services,
tests, and Tkinter view, ran the test suite and live smoke checks, and
drafted this document. Park reviewed the plan, approved the stack, and wrote
the reflections in the Thoughts section.

### What I would do differently

- Add a GUI smoke test that runs in pytest when a display is available, and
  skips cleanly when it is not.
- Make the time zone and refresh intervals editable in the window rather than
  fixed in the settings file.
- Persist chat history with a clear privacy note.
- Add a small cache with a timestamp so a failed refresh can show "last
  updated" instead of only a status message.
- Add a live integration test marker so network checks are opt-in and never
  confused with the mocked suite.

## Appendix

### A. Pytest output

```text
$ nix-shell --run "python3 -m pytest -q"
.....................................                                    [100%]
37 passed in 0.03s
```

Module breakdown:

```text
tests/test_config.py    9
tests/test_api.py       6
tests/test_clock.py     4
tests/test_weather.py   6
tests/test_quote.py     3
tests/test_network.py   3
tests/test_chat.py      6
```

### B. Problems and fixes

| Problem | Symptom | Fix |
|---------|---------|-----|
| Missing JSON content type | `KeyError: 'Content-Type'` in the POST test | Set the header explicitly in `post_json` |
| Lost quote status | Wrapped error reported status `None` | Copy `status_code` when wrapping |
| Lost weather status | Unknown zip reported status `None` | Preserve 404 and copy other statuses |
| Duplicate clock loop | Each sync would add a one-second tick loop | Split `_update_clock_labels` from `_tick_clock` |
| Ambient environment | No pytest and no `_tkinter` | Supply one Python environment in `shell.nix` |
| ipapi.co rate limit | HTTP 429 during API probing | Use ipwho.is for the network card |
| Dead time API | worldtimeapi returned no response during probing | Use timeapi.io with a local fallback |
| No LaTeX engine | pandoc could not make a PDF by default | Add typst and use `--pdf-engine=typst` |
| Typst font fallback empty | PDF export stopped with "font fallback list must not be empty" | Add `dejavu_fonts`, pass the font path, and set the main and mono fonts |

### C. Files touched

| File | Version | Purpose |
|------|---------|---------|
| `park.jones.devdesk.py` | 0.3 | Entry point, Tkinter view, worker queue |
| `devdesk_config.py` | 0.2 | Constants, settings, AI environment |
| `devdesk_api.py` | 0.2 | Shared HTTP helpers and `ApiError` |
| `devdesk_clock.py` | 0.2 | Time and date with local fallback |
| `devdesk_weather.py` | 0.2 | Zip geocoding and forecast |
| `devdesk_quote.py` | 0.2 | Quote of the day |
| `devdesk_network.py` | 0.2 | Public IP, location, ISP |
| `devdesk_chat.py` | 0.2 | OpenAI-compatible chat client |
| `tests/` | 0.3 | 37 mocked tests |
| `shell.nix` | 1.2 | Python, Tkinter, pytest, PDF tools and fonts |
| `.gitignore` | 1.0 | Cache, runtime, and secret rules |
| `docjar/park.jones.psd.md` | 1.0 | Program development specification |
| `results.md` | 1.4 | Life-cycle test log |
| `README.md` | 1.3 | Run commands, module map, versions |
| `AIREADTHIS.md` | 1.1 | Per-prompt checklist and canonical paths |
| `AGENTS.md` | 1.1 | Repo rules, status, and canonical paths |
| `STANDARDS.md` | 1.1 | Repo authority and canonical paths |
| `docjar/notebin/wk8/prompts.md` | 2.0 | Prompt and AI response log |
| `docjar/notebin/wk8/imgbin/` | n/a | Screenshots used above |

### D. Run commands

```sh
nix-shell
run
runtests
pdf
```

The `pdf` alias exports this document beside its markdown source.
