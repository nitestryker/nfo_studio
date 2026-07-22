"""
settings.py

Application settings manager.

Loads settings from config/settings.json at startup, merges them over
defaults, and saves them back on change. Unknown or invalid values
fall back to defaults rather than crashing the app.
"""

from __future__ import annotations

import json
from typing import Any

from src.app.constants import DEFAULT_THEME, SETTINGS_FILE

DEFAULTS: dict[str, Any] = {
    "theme": DEFAULT_THEME,
    "recent_files": [],
    "recent_projects": [],
    "recent_chars": [],
    "favorite_templates": [],
    "last_template": "",
    "preview_theme": "DARK",
    "preview_scanlines": False,
    "preview_guide": False,
    "preview_zoom": 10,
    "autosave_enabled": True,
    "autosave_seconds": 30,
    "default_template": "",
    "default_export_theme": "DARK",
    "disabled_plugins": [],
    "window_width": 1280,
    "window_height": 800,
    "maximized": False,
}


class Settings:
    """Persistent application settings."""

    def __init__(self) -> None:
        self._settings: dict[str, Any] = dict(DEFAULTS)
        self.load()

    ###########################################################################
    # Persistence
    ###########################################################################

    def load(self) -> None:
        """Load settings from disk, merged over defaults."""
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        if not isinstance(data, dict):
            return

        for key in DEFAULTS:
            if key in data and isinstance(data[key], type(DEFAULTS[key])):
                self._settings[key] = data[key]

    def save(self) -> None:
        """Write settings to disk. Failures are non-fatal."""
        try:
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            SETTINGS_FILE.write_text(
                json.dumps(self._settings, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    ###########################################################################
    # Access
    ###########################################################################

    def get(self, key: str, default: Any = None) -> Any:
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings[key] = value

    def all(self) -> dict[str, Any]:
        return self._settings.copy()
