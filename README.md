# devdesk

<!-- version: 1.3 -->

A desktop dashboard for CIT 244 Python II, week 8. It shows time, date, local
weather by zip code, a daily quote, network identity, and an AI chat window.

Status: working desktop dashboard. All cards and the chat window are live.

## Run

```sh
nix-shell
run          # python3 park.jones.devdesk.py
```

Headless launch check:

```sh
nix-shell --run "python3 park.jones.devdesk.py --smoke-test"
```

AI chat uses Pollinations by default. Override it with:

```sh
export DEVDESK_AI_URL="https://example.test/v1/chat/completions"
export DEVDESK_AI_KEY="your-key"
export DEVDESK_AI_MODEL="your-model"
```

## Test

```sh
nix-shell --run "python3 -m pytest -v"
```

## Export the deliverable

```sh
nix-shell --run "pdf"
```

The `pdf` function in `shell.nix` runs pandoc from the deliverable directory so
the screenshot paths resolve, and passes the bundled DejaVu font path to
Typst.

## Module map

| Module | Responsibility | Status |
|--------|----------------|--------|
| `park.jones.devdesk.py` | Entry point, Tkinter view, worker queue, refresh scheduling | Done v0.3 |
| `devdesk_config.py` | Constants, environment overrides, settings persistence | Done v0.2 |
| `devdesk_api.py` | Shared HTTP session, timeout, `ApiError`, JSON helper | Done v0.2 |
| `devdesk_clock.py` | Time and date via timeapi.io with local fallback | Done v0.2 |
| `devdesk_weather.py` | Zip geocoding and Open-Meteo forecast | Done v0.2 |
| `devdesk_quote.py` | Random quote for the day | Done v0.2 |
| `devdesk_network.py` | Public IP, location, and ISP | Done v0.2 |
| `devdesk_chat.py` | AI chat client with environment override | Done v0.2 |

## Environment

`shell.nix` provides Python 3.13.15 with Tkinter 8.6, requests, and pytest,
plus pandoc, typst, and DejaVu fonts for PDF export.

## Versions

| Version | Features |
|---------|----------|
| v0.1 | Scaffold: Nix environment, `.gitignore`, PSD, results skeleton, README stub |
| v0.2 | Service layer: config, HTTP helpers, clock, weather, quote, network, chat, 37 mocked tests |
| v0.3 | Tkinter dashboard, worker queue, zip validation, settings save and load, live chat |

## Documentation

- `docjar/park.jones.psd.md`: program development specification
- `results.md`: full life-cycle test log
- `docjar/notebin/wk8/prompts.md`: prompt and AI response log
- `STANDARDS.md`: repo authority for layout, naming, and deliverables
