"""
theme.py

Visual identity for NFO Studio.

A custom ttkbootstrap theme ("scene") plus shared color / font
constants used by custom-drawn widgets (title bar, sidebar, cards).

Design language: modern flat dark UI with a 90s-2000s demo/warez
scene accent — near-black backgrounds, phosphor cyan + green
accents, monospace display type, box-drawing ornamentation.
"""

from __future__ import annotations

import tkinter.font as tkfont


###############################################################################
# Palette
###############################################################################

class Palette:
    """Central color palette. Everything visual references this."""

    # Backgrounds (darkest -> lightest)
    BG_TITLEBAR = "#08090d"     # custom title bar
    BG = "#0c0f14"              # app background
    BG_SIDEBAR = "#0a0d12"      # navigation rail
    BG_SURFACE = "#12161f"      # panels / cards
    BG_RAISED = "#1a2130"       # hover / raised elements
    BG_INPUT = "#10141c"        # text inputs / editors

    # Lines
    BORDER = "#222a3a"
    BORDER_FOCUS = "#2dd4ff"

    # Text
    FG = "#d6deea"
    FG_MUTED = "#69748c"
    FG_DIM = "#454f63"

    # Accents (the scene colors)
    CYAN = "#2dd4ff"            # primary accent
    GREEN = "#55ff88"           # phosphor green - branding / success
    MAGENTA = "#ff4d9d"         # hot magenta - highlights
    AMBER = "#ffb454"           # warnings
    RED = "#ff4d6d"             # danger / close button

    # Selection
    SELECT_BG = "#1e3a52"
    SELECT_FG = "#e6f7ff"


###############################################################################
# ttkbootstrap user theme
###############################################################################

SCENE_THEME = {
    "type": "dark",
    "colors": {
        "primary": Palette.CYAN,
        "secondary": "#232b3d",
        "success": Palette.GREEN,
        "info": "#7aa2f7",
        "warning": Palette.AMBER,
        "danger": Palette.RED,
        "light": Palette.FG,
        "dark": Palette.BG,
        "bg": Palette.BG,
        "fg": Palette.FG,
        "selectbg": Palette.SELECT_BG,
        "selectfg": Palette.SELECT_FG,
        "border": Palette.BORDER,
        "inputfg": Palette.FG,
        "inputbg": Palette.BG_INPUT,
        "active": Palette.BG_RAISED,
    },
}


def register_theme() -> None:
    """
    Register the "scene" theme with ttkbootstrap.

    Must be called BEFORE the first ttk.Window is created.
    """

    try:
        # Newer ttkbootstrap versions expose a user-theme registry.
        from ttkbootstrap.themes import user
        user.USER_THEMES["scene"] = SCENE_THEME
    except ImportError:
        # Older versions: inject alongside the built-in themes.
        from ttkbootstrap.themes import standard
        standard.STANDARD_THEMES["scene"] = SCENE_THEME


###############################################################################
# Fonts
###############################################################################

_MONO_CANDIDATES = (
    "Cascadia Mono",
    "JetBrains Mono",
    "Fira Code",
    "Consolas",
    "DejaVu Sans Mono",
    "Courier New",
)

_UI_CANDIDATES = (
    "Segoe UI",
    "Inter",
    "Helvetica Neue",
    "DejaVu Sans",
    "Arial",
)

_mono_family: str | None = None
_ui_family: str | None = None


def _pick(candidates: tuple[str, ...], fallback: str) -> str:
    available = set(tkfont.families())
    for name in candidates:
        if name in available:
            return name
    return fallback


def mono(size: int = 10, weight: str = "normal") -> tuple[str, int, str]:
    """Monospace font tuple (branding, editors, scene flavor)."""
    global _mono_family
    if _mono_family is None:
        _mono_family = _pick(_MONO_CANDIDATES, "TkFixedFont")
    return (_mono_family, size, weight)


def ui(size: int = 10, weight: str = "normal") -> tuple[str, int, str]:
    """Proportional UI font tuple (labels, body copy)."""
    global _ui_family
    if _ui_family is None:
        _ui_family = _pick(_UI_CANDIDATES, "TkDefaultFont")
    return (_ui_family, size, weight)
