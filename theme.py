"""
SimpleBankOrderly - Theme registry module.
Version: 1.7.0

Pure palette data plus tiny persistence, deliberately free of tkinter so it
imports cleanly on a headless box and every colour decision is unit-testable.

    THEMES            -> {name: {role: "#rrggbb"}}; every theme has the SAME
                         role set (guarded by a test), so switching can never
                         leave a widget without a colour.
    THEME             -> the ACTIVE palette, mutated IN PLACE by apply_theme()
                         so every `from theme import THEME` reference follows.
    apply_theme(name) -> activate a palette; unknown names fall back to Gruvbox.
    theme_names()     -> definition order, used to build the in-app toggle.
    history_tag_for_line(line) -> semantic tag for per-line history colouring.
    load/save/resolve -> session theme persistence in .bank_theme

Role map (all keys every theme must define):
    surfaces : base, pane, field_bg, field_bg_readonly, field_bg_disabled,
               surface_accent, surface_accent_active
    text     : text, text_muted, field_text, button_text, button_text_active,
               radio_select_bg, radio_selected_fg
    select   : select_bg, select_fg, focus_ring, border
    scrollbar: scrollbar_bg, scrollbar_trough, scrollbar_active
    semantic : success, error, warning, info   (history line tags)
"""

__version__ = "1.7.0"

import os

# NOTABLE: the in-app default when nothing is saved/overridden. The app ships
# on Gruvbox; Cloud Blue is the previous look, kept selectable so nothing is lost.
DEFAULT_THEME_NAME = "Gruvbox"

# NOTABLE: a plain-text dotfile beside the app holding the last chosen theme.
# Kept out of version control (see .gitignore) - it is per-machine preference.
SETTINGS_FILE_NAME = ".bank_theme"

# The exact set of roles every theme must provide. A test asserts each theme's
# keys match this tuple, so a half-defined palette can never be activated.
THEME_KEYS = (
    "base", "pane", "field_bg", "field_bg_readonly", "field_bg_disabled",
    "surface_accent", "surface_accent_active",
    "text", "text_muted", "field_text", "button_text", "button_text_active",
    "radio_select_bg", "radio_selected_fg",
    "select_bg", "select_fg", "focus_ring", "border",
    "scrollbar_bg", "scrollbar_trough", "scrollbar_active",
    "success", "error", "warning", "info",
)

# NOTABLE: Gruvbox dark (medium) - the standard palette:
#   bg0 #282828  bg0_h #1d2021  bg0_s #32302f  bg1 #3c3836  bg2 #504945  bg3 #665c54
#   fg1 #ebdbb2  fg0 #fbf1c7  gray #928374
#   red #fb4934  green #b8bb26  orange #fe8019  blue #458588  aqua #83a598
THEMES = {
    "Gruvbox": {
        "base": "#282828",
        "pane": "#1d2021",
        "field_bg": "#3c3836",
        "field_bg_readonly": "#32302f",
        "field_bg_disabled": "#504945",
        "surface_accent": "#504945",
        "surface_accent_active": "#665c54",
        "text": "#ebdbb2",
        "text_muted": "#928374",
        "field_text": "#ebdbb2",
        "button_text": "#ebdbb2",
        "button_text_active": "#fbf1c7",
        "radio_select_bg": "#458588",   # selected toggle reads as gruvbox blue
        "radio_selected_fg": "#fbf1c7",
        "select_bg": "#458588",
        "select_fg": "#fbf1c7",
        "focus_ring": "#83a598",
        "border": "#504945",
        "scrollbar_bg": "#3c3836",
        "scrollbar_trough": "#1d2021",
        "scrollbar_active": "#665c54",
        "success": "#b8bb26",           # green  - COMPLETED
        "error": "#fb4934",             # red    - FAILED
        "warning": "#fe8019",           # orange - Currency Transaction Report
        "info": "#83a598",              # aqua   - ready / informational
    },
    # NOTABLE: the original "dark cloud blue" look, re-expressed in the new
    # role set so it stays byte-for-byte equivalent in appearance.
    "Cloud Blue": {
        "base": "#4F587E",
        "pane": "#3A4262",
        "field_bg": "#E9EBF5",
        "field_bg_readonly": "#E9EBF5",
        "field_bg_disabled": "#C7CCDE",
        "surface_accent": "#7B87AE",
        "surface_accent_active": "#5E6A99",
        "text": "#E7EAF4",
        "text_muted": "#9BA3BF",
        "field_text": "#23283B",
        "button_text": "#E7EAF4",
        "button_text_active": "#E7EAF4",
        "radio_select_bg": "#E9EBF5",
        "radio_selected_fg": "#23283B",
        "select_bg": "#7B87AE",
        "select_fg": "#E7EAF4",
        "focus_ring": "#3A4262",
        "border": "#3A4262",
        "scrollbar_bg": "#5E6A99",
        "scrollbar_trough": "#3A4262",
        "scrollbar_active": "#7B87AE",
        "success": "#7FA650",
        "error": "#C15B5B",
        "warning": "#D9A441",
        "info": "#8FA6DA",
    },
}

# The ACTIVE palette. Mutated in place by apply_theme so live references update.
THEME = dict(THEMES[DEFAULT_THEME_NAME])


def theme_names():
    """Theme names in definition order (first is the shipped default)."""
    return list(THEMES.keys())


def get_theme(theme_name):
    """Palette dict for a name, or None when unknown."""
    return THEMES.get(theme_name)


def apply_theme(theme_name):
    """Activate a palette in place; unknown names fall back to Gruvbox.

    Returns the resolved theme name so callers can persist/display the theme
    that was actually applied rather than the rejected input.
    """
    resolved_name = theme_name if theme_name in THEMES else DEFAULT_THEME_NAME
    THEME.clear()
    THEME.update(THEMES[resolved_name])
    return resolved_name


# ------------------------- Per-line history colouring -------------------------
def history_tag_for_line(display_line):
    """Semantic tag for a history row, or None for plain text.

    NOTABLE: the CTR check runs FIRST because a reportable transaction line
    ends with "COMPLETED | Currency Transaction Report (CTR) required" - it
    should read as the orange warning, not the green success.
    """
    if "Currency Transaction Report" in display_line or "CTR" in display_line:
        return "warning"
    if "FAILED" in display_line:
        return "error"
    if "COMPLETED" in display_line:
        return "success"
    return None


def history_tag_theme_key(tag_name):
    """Which THEME role a history tag maps to (identity, kept explicit)."""
    return tag_name if tag_name in ("success", "error", "warning", "info") else None


# ------------------------- Session persistence -------------------------
def load_saved_theme(settings_path=None):
    """Last saved valid theme name, or None (missing/corrupt/unknown).

    NOTABLE: the default path is resolved at CALL time (not bound as a default
    argument) so tests can monkeypatch SETTINGS_FILE_NAME to a tmp file.
    """
    settings_path = settings_path or SETTINGS_FILE_NAME
    try:
        with open(settings_path, "r", encoding="utf-8") as settings_file:
            saved_name = settings_file.read().strip()
    except OSError:
        return None
    return saved_name if saved_name in THEMES else None


def save_theme(theme_name, settings_path=None):
    """Persist a valid theme name; returns True when written.

    NOTABLE: persistence is best-effort - a read-only working directory just
    means the preference does not survive the next launch, never a crash.
    """
    if theme_name not in THEMES:
        return False
    settings_path = settings_path or SETTINGS_FILE_NAME
    try:
        with open(settings_path, "w", encoding="utf-8") as settings_file:
            settings_file.write(theme_name + "\n")
        return True
    except OSError:
        return False


def resolve_startup_theme(settings_path=None):
    """Choose the launch theme: BANK_THEME env > saved file > Gruvbox.

    NOTABLE: an env override is intentionally NOT written back to the settings
    file, so a one-off `BANK_THEME=...` run does not disturb the saved choice.
    """
    env_theme = os.environ.get("BANK_THEME")
    if env_theme in THEMES:
        return env_theme
    saved_theme = load_saved_theme(settings_path)
    if saved_theme:
        return saved_theme
    return DEFAULT_THEME_NAME
