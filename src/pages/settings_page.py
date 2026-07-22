"""
settings_page.py

Settings page — app theme note, default template, autosave, and
export defaults. Changes persist immediately.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage
from src.services.export_service import EXPORT_THEMES


class SettingsPage(ToolPage):
    """Application settings."""

    PAGE_TITLE = "Settings"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        self.tool_header(outer, "Settings")

        self.body = tk.Frame(outer, bg=Palette.BG)
        self.body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    def on_show(self) -> None:
        self._render()

    def _settings(self):
        main = self._main()
        return main.settings if main else None

    def _render(self) -> None:
        for child in self.body.winfo_children():
            child.destroy()

        settings = self._settings()
        main = self._main()
        if settings is None:
            return

        # ── Default template ───────────────────────────────────────────
        self.section_heading(self.body, "DEFAULTS")

        self.labeled(self.body, "Default template (Composer)")
        templates = main.template_service.all() if main else []
        names = ["(first available)"] + [t.name for t in templates]
        self._tmpl_by_name = {t.name: t.id for t in templates}

        current_id = settings.get("default_template", "")
        current_name = next(
            (t.name for t in templates if t.id == current_id),
            "(first available)")

        self.tmpl_var = tk.StringVar(value=current_name)
        combo = ttk.Combobox(
            self.body, textvariable=self.tmpl_var, values=names,
            state="readonly", font=theme.ui(9), width=28,
        )
        combo.pack(anchor="w")
        combo.bind("<<ComboboxSelected>>", lambda e: self._save_template())

        self.labeled(self.body, "Default export theme")
        self.export_var = tk.StringVar(
            value=settings.get("default_export_theme", "DARK"))
        ecombo = ttk.Combobox(
            self.body, textvariable=self.export_var,
            values=list(EXPORT_THEMES), state="readonly",
            font=theme.ui(9), width=14,
        )
        ecombo.pack(anchor="w")
        ecombo.bind("<<ComboboxSelected>>",
                    lambda e: self._save("default_export_theme",
                                         self.export_var.get()))

        # ── Autosave ───────────────────────────────────────────────────
        self.section_heading(self.body, "AUTOSAVE")

        self.autosave_var = tk.BooleanVar(
            value=settings.get("autosave_enabled", True))
        self.autosave_var.trace_add("write", lambda *_: self._save_autosave())
        ttk.Checkbutton(
            self.body, text="Enable autosave + crash recovery",
            variable=self.autosave_var,
            bootstyle="primary-round-toggle",
        ).pack(anchor="w", pady=(2, 6))

        self.labeled(self.body, "Autosave interval (seconds)")
        self.interval_var = tk.IntVar(
            value=settings.get("autosave_seconds", 30))
        spin = ttk.Spinbox(
            self.body, from_=5, to=600, increment=5,
            textvariable=self.interval_var, font=theme.ui(9), width=8,
            command=self._save_autosave,
        )
        spin.bind("<KeyRelease>", lambda e: self._save_autosave())
        spin.pack(anchor="w")

        # ── App theme note ─────────────────────────────────────────────
        self.section_heading(self.body, "APPEARANCE")
        tk.Label(
            self.body,
            text="App theme: Scene (dark). Preview themes are chosen "
                 "per-document from the preview pane header.",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
            anchor="w", justify="left", wraplength=560,
        ).pack(fill="x", pady=(2, 0))

    ###########################################################################
    # Persistence
    ###########################################################################

    def _save(self, key: str, value) -> None:
        settings = self._settings()
        if settings:
            settings.set(key, value)
            settings.save()
            main = self._main()
            if main:
                main.status_bar.set_status("Settings saved")

    def _save_template(self) -> None:
        name = self.tmpl_var.get()
        template_id = self._tmpl_by_name.get(name, "")
        self._save("default_template", template_id)

    def _save_autosave(self) -> None:
        settings = self._settings()
        if settings is None:
            return
        settings.set("autosave_enabled", bool(self.autosave_var.get()))
        try:
            settings.set("autosave_seconds", max(5, int(self.interval_var.get())))
        except (tk.TclError, ValueError):
            pass
        settings.save()

        main = self._main()
        if main:
            main.documents.apply_autosave_settings()
            main.status_bar.set_status("Autosave settings saved")
