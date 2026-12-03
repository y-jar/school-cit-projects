"""devdesk, a desktop dashboard for CIT 244 Python II, week 8.

Author: Park Jones
What: Displays time, date, zip-based weather, a daily quote, network
identity, and an AI chat window. API calls run on worker threads and report
back through a queue so the Tkinter window stays responsive.
How: Run ``python3 park.jones.devdesk.py`` from the repository root inside
``nix-shell``. Set ``DEVDESK_AI_URL``, ``DEVDESK_AI_KEY``, and
``DEVDESK_AI_MODEL`` to override the default keyless AI provider. Add
``--smoke-test`` to build the window and close it automatically.

Run the app with: python3 park.jones.devdesk.py
"""

# version: 0.3

from __future__ import annotations

import queue
import sys
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from tkinter import ttk
from typing import Callable

from devdesk_chat import CHAT_MAX_CHARS, ChatMessage, fetch_reply
from devdesk_clock import DEFAULT_TIME_ZONE, TimeDateSnapshot, fetch_time_date
from devdesk_config import (
    AiConfig,
    Settings,
    ai_config_from_env,
    load_settings,
    save_settings,
)
from devdesk_network import NetworkSnapshot, fetch_network
from devdesk_quote import QuoteSnapshot, fetch_quote
from devdesk_weather import WeatherSnapshot, fetch_weather

WINDOW_TITLE = "devdesk"
WINDOW_SIZE = "1100x780"
MINIMUM_WIDTH = 900
MINIMUM_HEIGHT = 640
CLOCK_SYNC_MILLISECONDS = 300_000
EVENT_POLL_MILLISECONDS = 150

COLOR_BACKGROUND = "#0f1419"
COLOR_CARD = "#171e26"
COLOR_INPUT = "#0c1116"
COLOR_BORDER = "#27313d"
COLOR_TEXT = "#e6edf3"
COLOR_MUTED = "#93a1b1"
COLOR_ACCENT = "#5cc8ff"
COLOR_ACCENT_DARK = "#2a7d9e"
COLOR_ERROR = "#ff7b72"

FONT_BODY = ("DejaVu Sans", 10)
FONT_SMALL = ("DejaVu Sans", 9)
FONT_MONO = ("DejaVu Sans Mono", 10)
FONT_TIME = ("DejaVu Sans Mono", 42, "bold")
FONT_TEMPERATURE = ("DejaVu Sans", 34, "bold")
FONT_TITLE = ("DejaVu Sans", 24, "bold")
FONT_CARD_TITLE = ("DejaVu Sans", 9, "bold")


@dataclass(frozen=True, slots=True)
class WorkerResult:
    """One finished background operation."""

    kind: str
    generation: int
    payload: object | None = None
    error: str | None = None


class DevDeskApp:
    """Tkinter view and controller for the devdesk dashboard."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.closing = False
        loaded = load_settings()
        self.settings: Settings = loaded.settings
        self.ai_config: AiConfig = ai_config_from_env()
        self.generations: dict[str, int] = {
            "clock": 0,
            "weather": 0,
            "quote": 0,
            "network": 0,
            "chat": 0,
        }
        self.events: queue.Queue[WorkerResult] = queue.Queue()
        self.executor = ThreadPoolExecutor(
            max_workers=4,
            thread_name_prefix="devdesk",
        )
        self.clock_offset_seconds = 0.0
        self.chat_history: list[ChatMessage] = []
        self.chat_pending = False

        self._configure_window()
        self._configure_styles()
        self._build_layout()
        self._append_chat(
            "devdesk",
            "Ask anything. Ctrl+Enter sends and Clear resets the transcript.",
            "meta",
        )
        if loaded.warning:
            self._set_status(loaded.warning, error=True)
        else:
            self._set_status("Starting devdesk...")

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(100, self._tick_clock)
        self.root.after(100, self._poll_events)
        self.root.after(100, self._start_refreshes)

    def _configure_window(self) -> None:
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(MINIMUM_WIDTH, MINIMUM_HEIGHT)
        self.root.configure(bg=COLOR_BACKGROUND)
        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "TButton",
            background=COLOR_ACCENT_DARK,
            foreground=COLOR_TEXT,
            borderwidth=0,
            focusthickness=0,
            padding=(10, 6),
            font=FONT_SMALL,
        )
        style.map(
            "TButton",
            background=[("active", COLOR_ACCENT), ("disabled", COLOR_BORDER)],
            foreground=[("disabled", COLOR_MUTED)],
        )
        style.configure(
            "TEntry",
            fieldbackground=COLOR_INPUT,
            foreground=COLOR_TEXT,
            insertcolor=COLOR_TEXT,
            bordercolor=COLOR_BORDER,
            lightcolor=COLOR_BORDER,
            darkcolor=COLOR_BORDER,
            padding=6,
        )
        style.configure(
            "Vertical.TScrollbar",
            background=COLOR_CARD,
            troughcolor=COLOR_INPUT,
            bordercolor=COLOR_CARD,
            arrowcolor=COLOR_MUTED,
        )

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(16, 8),
        )
        tk.Label(
            header,
            text="devdesk",
            bg=COLOR_BACKGROUND,
            fg=COLOR_TEXT,
            font=FONT_TITLE,
        ).pack(side="left")
        tk.Label(
            header,
            text="  CIT 244 Python II, week 8",
            bg=COLOR_BACKGROUND,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
        ).pack(side="left", pady=(10, 0))

        content = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        content.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="nsew",
            padx=20,
        )
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left_column = tk.Frame(content, bg=COLOR_BACKGROUND)
        left_column.grid(row=0, column=0, sticky="nsew")
        left_column.columnconfigure(0, weight=1)
        left_column.rowconfigure(2, weight=1)

        right_column = tk.Frame(content, bg=COLOR_BACKGROUND)
        right_column.grid(row=0, column=1, sticky="nsew")
        right_column.columnconfigure(0, weight=1)
        right_column.rowconfigure(0, weight=1)

        self._build_clock_card(left_column, row=0)
        self._build_weather_card(left_column, row=1)
        self._build_quote_card(left_column, row=2)
        self._build_network_card(left_column, row=3)
        self._build_chat_card(right_column, row=0)

        status_frame = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        status_frame.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(0, 12),
        )
        self.status_var = tk.StringVar(value="")
        self.status_label = tk.Label(
            status_frame,
            textvariable=self.status_var,
            bg=COLOR_BACKGROUND,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
            anchor="w",
        )
        self.status_label.pack(fill="x")

    def _make_card(
        self,
        parent: tk.Widget,
        title: str,
        row: int,
        column: int,
        *,
        sticky: str = "nsew",
        padx: tuple[int, int] = (0, 12),
    ) -> tuple[tk.Frame, tk.Frame, tk.Frame]:
        card = tk.Frame(
            parent,
            bg=COLOR_CARD,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
            bd=0,
        )
        card.grid(
            row=row,
            column=column,
            sticky=sticky,
            padx=padx,
            pady=(0, 12),
        )
        header = tk.Frame(card, bg=COLOR_CARD)
        header.pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(
            header,
            text=title.upper(),
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_CARD_TITLE,
        ).pack(side="left")
        body = tk.Frame(card, bg=COLOR_CARD)
        body.pack(fill="both", expand=True, padx=16, pady=(8, 14))
        return card, header, body

    def _build_clock_card(self, parent: tk.Widget, row: int) -> None:
        _, header, body = self._make_card(
            parent,
            "Clock and date",
            row,
            0,
            sticky="ew",
        )
        ttk.Button(
            header,
            text="Sync",
            command=self.refresh_clock,
        ).pack(side="right")

        self.clock_time_var = tk.StringVar(value="--:--:--")
        tk.Label(
            body,
            textvariable=self.clock_time_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=FONT_TIME,
            anchor="w",
        ).pack(fill="x")
        self.clock_date_var = tk.StringVar(value="Loading date...")
        tk.Label(
            body,
            textvariable=self.clock_date_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))
        self.clock_zone_var = tk.StringVar(value="")
        tk.Label(
            body,
            textvariable=self.clock_zone_var,
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

    def _build_weather_card(self, parent: tk.Widget, row: int) -> None:
        _, _, body = self._make_card(
            parent,
            "Weather by zip code",
            row,
            0,
            sticky="ew",
        )
        zip_row = tk.Frame(body, bg=COLOR_CARD)
        zip_row.pack(fill="x")
        tk.Label(
            zip_row,
            text="Zip",
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
        ).pack(side="left", padx=(0, 6))
        self.zip_var = tk.StringVar(value=self.settings.zip_code)
        zip_entry = ttk.Entry(zip_row, textvariable=self.zip_var, width=9)
        zip_entry.pack(side="left")
        zip_entry.bind("<Return>", lambda event: self._apply_zip())
        ttk.Button(
            zip_row,
            text="Update",
            command=self._apply_zip,
        ).pack(side="left", padx=8)

        temperature_row = tk.Frame(body, bg=COLOR_CARD)
        temperature_row.pack(fill="x", pady=(10, 0))
        self.weather_temp_var = tk.StringVar(value="--°F")
        tk.Label(
            temperature_row,
            textvariable=self.weather_temp_var,
            bg=COLOR_CARD,
            fg=COLOR_ACCENT,
            font=FONT_TEMPERATURE,
        ).pack(side="left")
        self.weather_condition_var = tk.StringVar(value="Loading weather...")
        tk.Label(
            temperature_row,
            textvariable=self.weather_condition_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=FONT_BODY,
            justify="left",
            wraplength=240,
        ).pack(side="left", padx=(14, 0), anchor="s", pady=(0, 8))

        self.weather_place_var = tk.StringVar(value="")
        tk.Label(
            body,
            textvariable=self.weather_place_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(6, 0))
        self.weather_details_var = tk.StringVar(value="")
        tk.Label(
            body,
            textvariable=self.weather_details_var,
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

    def _build_quote_card(self, parent: tk.Widget, row: int) -> None:
        _, header, body = self._make_card(
            parent,
            "Quote of the day",
            row,
            0,
            sticky="nsew",
        )
        ttk.Button(
            header,
            text="New quote",
            command=self.refresh_quote,
        ).pack(side="right")

        self.quote_text_var = tk.StringVar(value="Loading a quote...")
        quote_label = tk.Label(
            body,
            textvariable=self.quote_text_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=("DejaVu Sans", 12, "italic"),
            justify="left",
            anchor="nw",
            wraplength=420,
        )
        quote_label.pack(fill="both", expand=True, anchor="w")
        body.bind(
            "<Configure>",
            lambda event: quote_label.configure(
                wraplength=max(240, event.width - 10)
            ),
        )
        self.quote_author_var = tk.StringVar(value="")
        tk.Label(
            body,
            textvariable=self.quote_author_var,
            bg=COLOR_CARD,
            fg=COLOR_ACCENT,
            font=FONT_SMALL,
            anchor="e",
        ).pack(fill="x", pady=(8, 0))

    def _build_network_card(self, parent: tk.Widget, row: int) -> None:
        _, header, body = self._make_card(
            parent,
            "Network identity",
            row,
            0,
            sticky="ew",
        )
        ttk.Button(
            header,
            text="Refresh",
            command=self.refresh_network,
        ).pack(side="right")

        self.network_ip_var = tk.StringVar(value="--")
        tk.Label(
            body,
            textvariable=self.network_ip_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=("DejaVu Sans Mono", 20, "bold"),
            anchor="w",
        ).pack(fill="x")
        self.network_location_var = tk.StringVar(value="Looking up your network...")
        tk.Label(
            body,
            textvariable=self.network_location_var,
            bg=COLOR_CARD,
            fg=COLOR_TEXT,
            font=FONT_BODY,
            anchor="w",
        ).pack(fill="x", pady=(6, 0))
        self.network_isp_var = tk.StringVar(value="")
        tk.Label(
            body,
            textvariable=self.network_isp_var,
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

    def _build_chat_card(self, parent: tk.Widget, row: int) -> None:
        _, header, body = self._make_card(
            parent,
            "AI chat",
            row,
            0,
            sticky="nsew",
        )
        tk.Label(
            header,
            text="  Pollinations by default",
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
        ).pack(side="left")

        transcript_frame = tk.Frame(body, bg=COLOR_CARD)
        transcript_frame.pack(fill="both", expand=True)
        transcript_frame.columnconfigure(0, weight=1)
        transcript_frame.rowconfigure(0, weight=1)

        self.chat_transcript = tk.Text(
            transcript_frame,
            height=12,
            wrap="word",
            bg=COLOR_INPUT,
            fg=COLOR_TEXT,
            insertbackground=COLOR_TEXT,
            relief="flat",
            padx=10,
            pady=8,
            font=FONT_BODY,
            state="disabled",
        )
        self.chat_transcript.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            transcript_frame,
            orient="vertical",
            command=self.chat_transcript.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.chat_transcript.configure(yscrollcommand=scrollbar.set)
        self.chat_transcript.tag_configure("user", foreground=COLOR_ACCENT)
        self.chat_transcript.tag_configure("assistant", foreground=COLOR_TEXT)
        self.chat_transcript.tag_configure(
            "meta",
            foreground=COLOR_MUTED,
            font=FONT_SMALL,
        )
        self.chat_transcript.tag_configure("error", foreground=COLOR_ERROR)

        self.chat_input = tk.Text(
            body,
            height=3,
            wrap="word",
            bg=COLOR_INPUT,
            fg=COLOR_TEXT,
            insertbackground=COLOR_TEXT,
            relief="flat",
            padx=10,
            pady=8,
            font=FONT_BODY,
            highlightbackground=COLOR_BORDER,
            highlightthickness=1,
        )
        self.chat_input.pack(fill="x", pady=(10, 6))
        self.chat_input.bind("<Control-Return>", self._on_ctrl_enter)

        button_row = tk.Frame(body, bg=COLOR_CARD)
        button_row.pack(fill="x")
        self.send_button = ttk.Button(
            button_row,
            text="Send",
            command=self._send_chat,
        )
        self.send_button.pack(side="left")
        ttk.Button(
            button_row,
            text="Clear",
            command=self._clear_chat,
        ).pack(side="left", padx=8)
        tk.Label(
            button_row,
            text="Ctrl+Enter to send",
            bg=COLOR_CARD,
            fg=COLOR_MUTED,
            font=FONT_SMALL,
        ).pack(side="right")

    def _start_refreshes(self) -> None:
        if self.closing:
            return
        self._schedule_clock_sync()
        self._schedule_weather_refresh()
        self._schedule_quote_refresh()
        self._schedule_network_refresh()

    def _schedule_clock_sync(self) -> None:
        if self.closing:
            return
        self.refresh_clock()
        self.root.after(CLOCK_SYNC_MILLISECONDS, self._schedule_clock_sync)

    def _schedule_weather_refresh(self) -> None:
        if self.closing:
            return
        self.refresh_weather()
        delay = self.settings.weather_refresh_minutes * 60_000
        self.root.after(delay, self._schedule_weather_refresh)

    def _schedule_quote_refresh(self) -> None:
        if self.closing:
            return
        self.refresh_quote()
        delay = self.settings.quote_refresh_minutes * 60_000
        self.root.after(delay, self._schedule_quote_refresh)

    def _schedule_network_refresh(self) -> None:
        if self.closing:
            return
        self.refresh_network()
        delay = self.settings.network_refresh_minutes * 60_000
        self.root.after(delay, self._schedule_network_refresh)

    def refresh_clock(self) -> None:
        if self.closing:
            return
        timeout = self.settings.http_timeout_seconds
        self._submit(
            "clock",
            lambda: fetch_time_date(DEFAULT_TIME_ZONE, timeout=timeout),
        )

    def refresh_weather(self) -> None:
        if self.closing:
            return
        zip_code = self.settings.zip_code
        timeout = self.settings.http_timeout_seconds
        self._submit(
            "weather",
            lambda: fetch_weather(zip_code, timeout=timeout),
        )

    def refresh_quote(self) -> None:
        if self.closing:
            return
        timeout = self.settings.http_timeout_seconds
        self._submit("quote", lambda: fetch_quote(timeout=timeout))

    def refresh_network(self) -> None:
        if self.closing:
            return
        timeout = self.settings.http_timeout_seconds
        self._submit("network", lambda: fetch_network(timeout=timeout))

    def _apply_zip(self) -> None:
        zip_code = self.zip_var.get().strip()
        if len(zip_code) != 5 or not zip_code.isdigit():
            self._set_status("Enter a five digit US zip code.", error=True)
            return

        if zip_code != self.settings.zip_code:
            self.settings = replace(self.settings, zip_code=zip_code)
            self._save_settings()
        self._set_status(f"Looking up weather for {zip_code}...")
        self.refresh_weather()

    def _save_settings(self) -> None:
        try:
            save_settings(self.settings)
        except OSError as error:
            self._set_status(f"Could not save settings: {error}", error=True)

    def _submit(
        self,
        kind: str,
        operation: Callable[[], object],
    ) -> None:
        self.generations[kind] += 1
        generation = self.generations[kind]

        def run_operation() -> None:
            try:
                payload = operation()
            except Exception as error:  # Worker threads must never die silently.
                self.events.put(
                    WorkerResult(
                        kind=kind,
                        generation=generation,
                        error=str(error),
                    )
                )
            else:
                self.events.put(
                    WorkerResult(
                        kind=kind,
                        generation=generation,
                        payload=payload,
                    )
                )

        self.executor.submit(run_operation)

    def _poll_events(self) -> None:
        if self.closing:
            return
        while True:
            try:
                result = self.events.get_nowait()
            except queue.Empty:
                break
            if result.generation != self.generations.get(result.kind):
                continue
            if result.error is not None:
                self._handle_error(result.kind, result.error)
            else:
                self._apply_result(result.kind, result.payload)
        self.root.after(EVENT_POLL_MILLISECONDS, self._poll_events)

    def _apply_result(self, kind: str, payload: object | None) -> None:
        if kind == "clock" and isinstance(payload, TimeDateSnapshot):
            self.clock_offset_seconds = self._clock_offset(payload)
            self.clock_zone_var.set(f"{payload.time_zone}  ({payload.source})")
            self._update_clock_labels()
            if payload.source == "local":
                self._set_status(
                    "Time API unavailable, using the local clock.",
                    error=True,
                )
            else:
                self._set_status("Clock synced from timeapi.io.")
        elif kind == "weather" and isinstance(payload, WeatherSnapshot):
            state = f", {payload.state}" if payload.state else ""
            self.weather_place_var.set(f"{payload.place_name}{state}")
            self.weather_temp_var.set(f"{payload.temperature_f:.0f}°F")
            self.weather_condition_var.set(payload.condition)
            self.weather_details_var.set(
                f"High {payload.high_f:.0f}°F    "
                f"Low {payload.low_f:.0f}°F    "
                f"Wind {payload.wind_mph:.1f} mph"
            )
            self._set_status(
                f"Weather updated at {self._time_text()} from {payload.source}."
            )
        elif kind == "quote" and isinstance(payload, QuoteSnapshot):
            self.quote_text_var.set(f'"{payload.text}"')
            self.quote_author_var.set(f"- {payload.author}")
            self._set_status(
                f"Quote updated at {self._time_text()} from {payload.source}."
            )
        elif kind == "network" and isinstance(payload, NetworkSnapshot):
            self.network_ip_var.set(payload.ip_address)
            self.network_location_var.set(
                f"{payload.city}, {payload.region}, {payload.country}"
            )
            self.network_isp_var.set(payload.isp)
            self._set_status(
                f"Network updated at {self._time_text()} from {payload.source}."
            )
        elif kind == "chat" and isinstance(payload, ChatMessage):
            self.chat_pending = False
            self.send_button.state(["!disabled"])
            self.chat_history.append(payload)
            self._append_chat("devdesk", payload.content, "assistant")
            self._set_status("AI replied.")

    def _handle_error(self, kind: str, message: str) -> None:
        if kind == "chat":
            self.chat_pending = False
            self.send_button.state(["!disabled"])
            self._append_chat("devdesk", f"AI unavailable: {message}", "error")
            self._set_status(f"Chat error: {message}", error=True)
            return
        self._set_status(f"{kind.title()} issue: {message}", error=True)

    def _tick_clock(self) -> None:
        if self.closing:
            return
        self._update_clock_labels()
        self.root.after(1000, self._tick_clock)

    def _update_clock_labels(self) -> None:
        display_time = datetime.now() + timedelta(seconds=self.clock_offset_seconds)
        self.clock_time_var.set(display_time.strftime("%H:%M:%S"))
        self.clock_date_var.set(
            f"{display_time.strftime('%A, %B')} "
            f"{display_time.day}, {display_time.year}"
        )

    def _clock_offset(self, snapshot: TimeDateSnapshot) -> float:
        try:
            hours, minutes, seconds = (
                int(part) for part in snapshot.time_text.split(":")
            )
        except ValueError:
            return 0.0
        api_seconds = hours * 3600 + minutes * 60 + seconds
        fetched_local = snapshot.fetched_at.astimezone()
        fetched_seconds = (
            fetched_local.hour * 3600
            + fetched_local.minute * 60
            + fetched_local.second
        )
        offset = float(api_seconds - fetched_seconds)
        if offset > 43_200:
            offset -= 86_400
        elif offset < -43_200:
            offset += 86_400
        return offset

    def _send_chat(self) -> None:
        if self.chat_pending or self.closing:
            return
        message_text = self.chat_input.get("1.0", "end").strip()
        if not message_text:
            self._set_status("Enter a message before sending.", error=True)
            return
        if len(message_text) > CHAT_MAX_CHARS:
            self._set_status(
                f"Messages are limited to {CHAT_MAX_CHARS} characters.",
                error=True,
            )
            return

        self.chat_input.delete("1.0", "end")
        user_message = ChatMessage(
            role="user",
            content=message_text,
            created_at=datetime.now(),
        )
        self.chat_history.append(user_message)
        self._append_chat("you", message_text, "user")
        self.chat_pending = True
        self.send_button.state(["disabled"])
        self._set_status("Waiting for the AI...")

        history_snapshot = tuple(self.chat_history)
        timeout = self.settings.http_timeout_seconds
        config = self.ai_config
        self._submit(
            "chat",
            lambda: fetch_reply(
                history_snapshot,
                config=config,
                timeout=timeout,
            ),
        )

    def _on_ctrl_enter(self, event: tk.Event) -> str:
        self._send_chat()
        return "break"

    def _clear_chat(self) -> None:
        self.generations["chat"] += 1
        self.chat_pending = False
        self.send_button.state(["!disabled"])
        self.chat_history.clear()
        self.chat_transcript.configure(state="normal")
        self.chat_transcript.delete("1.0", "end")
        self.chat_transcript.configure(state="disabled")
        self._append_chat(
            "devdesk",
            "Transcript cleared. Ask anything.",
            "meta",
        )
        self._set_status("Chat cleared.")

    def _append_chat(self, speaker: str, text: str, tag: str) -> None:
        self.chat_transcript.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_transcript.insert(
            "end",
            f"{speaker}  {timestamp}\n",
            "meta",
        )
        self.chat_transcript.insert("end", f"{text}\n\n", tag)
        self.chat_transcript.configure(state="disabled")
        self.chat_transcript.see("end")

    def _time_text(self) -> str:
        return datetime.now().strftime("%H:%M:%S")

    def _set_status(self, message: str, *, error: bool = False) -> None:
        if self.closing:
            return
        self.status_var.set(message)
        self.status_label.configure(fg=COLOR_ERROR if error else COLOR_MUTED)

    def close(self) -> None:
        if self.closing:
            return
        self.closing = True
        try:
            save_settings(self.settings)
        except OSError:
            pass
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main() -> int:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"devdesk could not open a window: {error}")
        return 1

    app = DevDeskApp(root)
    if "--smoke-test" in sys.argv[1:]:
        root.after(3_500, app.close)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
