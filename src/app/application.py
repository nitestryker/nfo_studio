"""
application.py

Application bootstrap for NFO Studio.

Installs a global exception handler so that no unexpected error can
kill the app silently — errors are logged and shown to the user in a
friendly dialog, and the app keeps running.
"""

from __future__ import annotations

import tkinter as tk
import traceback

import ttkbootstrap as ttk

from src.app.constants import DEFAULT_THEME, FULL_APP_NAME
from src.app.logger import setup_logger
from src.app.settings import Settings
from src.app.theme import register_theme
from src.gui.main_window import MainWindow


class Application:
    """Main application controller."""

    def __init__(self) -> None:
        self.logger = setup_logger()
        self.logger.info("Initializing %s", FULL_APP_NAME)

        self._seed_user_data()

        self.settings = Settings()

        # Register the custom "scene" theme BEFORE creating the window.
        register_theme()

        # Create the main window (fall back to the default theme if
        # settings name one that doesn't exist).
        try:
            self.root = ttk.Window(
                themename=self.settings.get("theme", DEFAULT_THEME)
            )
        except Exception:
            self.logger.warning("Theme load failed; using default.")
            self.root = ttk.Window(themename=DEFAULT_THEME)

        # Catch-all for exceptions raised inside Tk callbacks.
        self.root.report_callback_exception = self._handle_exception

        self.window = MainWindow(self.root, self.settings)

        self.logger.info("Application initialized successfully.")

    ###########################################################################
    # First-run setup (frozen builds)
    ###########################################################################

    def _seed_user_data(self) -> None:
        """
        On a frozen build, writable dirs live next to the executable and
        start empty. Seed the demo plugin from the read-only bundle so a
        first-time user sees a working example, and ensure the writable
        directories exist.
        """
        import shutil
        import sys
        from src.app.constants import (
            BUNDLE_ROOT, CONFIG_DIR, EXPORT_DIR, LOG_DIR, PLUGIN_DIR,
        )

        for folder in (CONFIG_DIR, LOG_DIR, EXPORT_DIR, PLUGIN_DIR):
            try:
                folder.mkdir(parents=True, exist_ok=True)
            except OSError:
                pass

        # Only seed when frozen and the writable plugins dir is empty.
        if not getattr(sys, "frozen", False):
            return

        bundled_plugins = BUNDLE_ROOT / "plugins"
        try:
            already = any(PLUGIN_DIR.iterdir())
        except OSError:
            already = True

        if bundled_plugins.exists() and not already:
            for item in bundled_plugins.iterdir():
                if not item.is_dir():
                    continue
                dest = PLUGIN_DIR / item.name
                if not dest.exists():
                    try:
                        shutil.copytree(item, dest)
                    except OSError:
                        pass

    ###########################################################################
    # Global error handling
    ###########################################################################

    def _handle_exception(self, exc_type, exc_value, exc_tb) -> None:
        """Last-resort handler: log everything, tell the user calmly."""
        # KeyboardInterrupt should still exit cleanly.
        if issubclass(exc_type, KeyboardInterrupt):
            self.root.quit()
            return

        detail = "".join(traceback.format_exception(
            exc_type, exc_value, exc_tb))
        self.logger.error("Unhandled exception:\n%s", detail)

        try:
            from tkinter import messagebox
            messagebox.showerror(
                "Something went wrong",
                f"An unexpected error occurred:\n\n"
                f"{exc_type.__name__}: {exc_value}\n\n"
                f"The error has been logged. You can keep working — "
                f"if it persists, save your work and restart.",
                parent=self.root,
            )
        except Exception:
            pass  # never let the error handler itself crash the app

    ###########################################################################
    # Lifecycle
    ###########################################################################

    def run(self) -> None:
        """Start the application."""
        self.logger.info("Starting main event loop.")
        self.root.after(400, self.window.offer_recovery)
        try:
            self.root.mainloop()
        except Exception:
            self.logger.exception("Fatal error in main loop")
            raise
        self.logger.info("Application closed.")
