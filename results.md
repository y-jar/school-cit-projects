# devdesk Test Results Log

Version: v0.3 | Latest run: 2026-10-21 | Runner: nix-shell --run "python3 -m pytest -v" | 37/37 passed

<!-- version: 1.3 -->

## v0.3 run - 2026-10-21 (latest, 37/37 automated passed)

This version adds the Tkinter dashboard in `park.jones.devdesk.py`: clock
and date, weather by zip, quote, network identity, and AI chat. API work runs
on a worker pool and returns through a queue, so the window stays responsive.
The window also loads and saves `devdesk_settings.json`, validates zips, and
turns service errors into status messages.

The 37 automated service tests still pass. Manual GUI checks were run on the
live desktop session and are listed separately from pytest.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Auto | Services | `python3 -m pytest -v` runs the full mocked suite | 37/37 pass |
| Manual | Launch | `python3 park.jones.devdesk.py --smoke-test` builds and closes with exit 0 | Pass |
| Manual | Paint | All cards filled from live APIs: timeapi.io, Open-Meteo, dummyjson, ipwho.is | Pass |
| Manual | Zip input | `abc` shows "Enter a five digit US zip code." and makes no request | Pass |
| Manual | Zip update | `10001` resolved to New York City, NY, 51 F, Overcast | Pass |
| Manual | Chat | Sent "What is a REST API in one sentence?" and received an assistant reply | Pass |
| Manual | Settings | Zip changed, saved `devdesk_settings.json`, and reloaded on close | Pass |
| Manual | Close | Window closed cleanly, exit 0, executor shut down | Pass |
| Manual | Export | `nix-shell --run "pdf"` produced the 327K deliverable PDF with screenshots | Pass |

### Failed tests and fixes

No automated test failed in v0.3. Code review found one timer defect before
the version was logged.

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| Clock could tick more than once per second | `_apply_result` called the clock tick method, which rescheduled itself, so every five minute sync added another tick loop | Split label refresh into `_update_clock_labels` and call that from the sync path |
| PDF export: `font fallback list must not be empty` | Typst found no font family or font path in the Nix shell | Add `dejavu_fonts`, pass `--font-path`, and set `mainfont` and `monofont` in the `pdf` function |

### Live-run snippet

```text
$ nix-shell --run "python3 -m pytest -q"
37 passed in 0.03s

$ python3 park.jones.devdesk.py --smoke-test
exit 0

$ nix-shell --run "pdf"
exit 0
docjar/notebin/wk8/park.jones.devdeskwk8.pdf  327K

$ python3 /tmp/opencode/manual_gui_check.py
invalid zip status: Enter a five digit US zip code.
valid zip status: Looking up weather for 10001...
weather place: New York City, NY
weather temp: 51°F
weather condition: Overcast
network ip: 74.139.132.7
quote author: - Rumi
clock source: America/New_York  (timeapi.io)
closed cleanly
```

Screenshots:

- `docjar/notebin/wk8/imgbin/devdesk-v0.3-dashboard.png`
- `docjar/notebin/wk8/imgbin/devdesk-v0.3-chat.png`

## v0.2 run - 2026-10-21 (archived, 37/37 passed)

This version adds the full service layer: shared HTTP helpers, configuration
and settings persistence, time and date, zip-based weather, quote, network
identity, and AI chat. Every automated test uses mocked HTTP sessions. A
separate live smoke run against the real APIs also passed and is shown below.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Unit | Config | Defaults, normalization, round trip, corrupt JSON, AI env overrides | 9/9 pass |
| Unit | Shared API | GET and POST, headers, HTTP status, timeout, invalid JSON, non-object JSON | 6/6 pass |
| Unit | Clock | API parsing, HTTP failure fallback, bad payload fallback, invalid date fallback | 4/4 pass |
| Unit | Weather | Geocode, forecast parsing, invalid zip, unknown zip, incomplete data, code map | 6/6 pass |
| Unit | Quote | Parsing, empty quote, HTTP failure | 3/3 pass |
| Unit | Network | Parsing, rejection response, missing IP | 3/3 pass |
| Unit | Chat | Conversation payload, reply parsing, empty input, length limit, role check, API failure, empty reply | 6/6 pass |
| Live | Services | Real timeapi.io, zippopotam.us, Open-Meteo, dummyjson, ipwho.is, Pollinations | 5/5 pass |

### Failed tests and fixes

The first v0.2 run was 34/37. The three failures were real defects in the
service layer, not test mistakes.

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| `test_post_json_sends_body_and_headers`: `KeyError: 'Content-Type'` | `post_json` relied on requests to add the JSON content type, so the helper did not guarantee the header | Set `Content-Type: application/json` explicitly in `post_json` |
| `test_http_error_raises_api_error`: status was `None` instead of 503 | `fetch_quote` wrapped the original `ApiError` without copying its status code | Pass `status_code=error.status_code` when wrapping |
| `test_unknown_zip_has_friendly_message`: status was `None` instead of 404 | `fetch_weather` kept the friendly 404 text but dropped the status code | Pass `status_code=404` for unknown zips and preserve the status for other lookups |

The same status-preservation fix was applied to the network and chat wrappers
for consistency before the rerun.

### Live-run snippet

```text
$ nix-shell --run "python3 -m pytest -v"
collected 37 items
tests/test_api.py .......... (6)
tests/test_chat.py ......... (6)
tests/test_clock.py ........ (4)
tests/test_config.py ....... (9)
tests/test_network.py ...... (3)
tests/test_quote.py ........ (3)
tests/test_weather.py ...... (6)
37 passed in 0.03s

$ nix-shell --run "python3 -c '...service smoke test...'"
clock: 22:08:37 Wednesday, October 21, 2026 timeapi.io
weather: Beverly Hills CA 62.8 Slight rain 72.4 60.7 4.8
quote: Be active! Take on responsibility! Work for the things you b | Abdul Kalam
network: 74.139.132.7 Cynthiana Kentucky United States Charter Communications Inc
chat: devdesk ready
```

## v0.1 run - 2026-10-21 (archived, 0/0 passed)

This version established the scaffold: Nix environment, ignore rules,
program development specification, README stub, and this log. No app modules
or tests existed yet, so pytest collected zero items. The environment import
check passed under `nix-shell`.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Env | Python | `python3 --version` reports 3.13.15 | Pass |
| Env | Tkinter | `import tkinter` reports Tk 8.6 | Pass |
| Env | Dependencies | `import requests, pytest` reports requests 2.33.1, pytest 9.0.3 | Pass |
| Env | Test runner | `python3 -m pytest -v` collects 0 tests, exits 5 | Expected gap |

### Failed tests

None. The pytest exit code 5 reported that no tests existed yet; it was not a
failed assertion.

### Live-run snippet

```text
$ nix-shell --run "python3 --version && python3 -c 'import tkinter, requests, pytest; ...'"
Python 3.13.15
tkinter ok 8.6
requests 2.33.1
pytest 9.0.3

$ nix-shell --run "python3 -m pytest -v"
collected 0 items
no tests ran in 0.00s
```

## Thoughts (Jar) - v0.3

[AI INPUT] Draft candidate, edit or replace: The dashboard finally feels like
something I would keep open. The left column carries the facts and the right
column is the conversation. Moving the network card to the left made the two
halves balance and gave the chat the full height.

[AI INPUT] Draft candidate, edit or replace: The worker queue was the right
call. Every refresh returns to the same poll loop, and stale responses are
dropped by generation number. The timer bug I caught in review is a reminder
that `after` loops need one owner, not one per refresh.

[AI INPUT] Draft candidate, edit or replace: The chat reply came back in a few
seconds with live data still on screen, which is the exact behavior I wanted
from the assignment.

## Thoughts (Jar) - v0.2

[AI INPUT] Draft candidate, edit or replace: The service layer feels clean
because every module returns a small frozen dataclass and raises one error
type. The first test run caught two status-code losses that would have made
the weather card say "not found" without the view knowing why. Keeping the
status on wrapped errors is worth the extra lines.

[AI INPUT] Draft candidate, edit or replace: The live smoke run is the part I
trust most. All five external services answered and the chat reply came back
exactly as asked. The risk is still free API limits and outages, so the next
version needs to prove the dashboard stays usable when a card fails.

## Thoughts (Jar) - v0.1

[AI INPUT] Draft candidate, edit or replace: The scaffolding round fixed the
main environment problem early. The ambient Python had requests but no
pytest and no `_tkinter`, so the Nix shell now supplies one interpreter with
all three. The PSD locked the API choices before code existed, which made the
service tests straightforward.

[AI INPUT] Draft candidate, edit or replace: I wanted the first working
version to launch with a usable zip code and real values, not placeholder
text. That meant the service layer and the GUI needed to land close together,
even though they are separate milestones in the version plan.
