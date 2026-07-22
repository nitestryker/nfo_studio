"""
plugins_page.py

Plugins page — lists discovered plugins, what each provides, and lets
the user enable/disable them. A rescan button re-reads the folder.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.app.constants import PLUGIN_DIR
from src.pages.tool_page import ToolPage


class PluginsPage(ToolPage):
    """Plugin manager."""

    PAGE_TITLE = "Plugins"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        header = self.tool_header(outer, "Plugins")

        self.action_button(
            header, "⟳ RESCAN", Palette.CYAN, self._rescan,
        ).pack(side="right")

        tk.Label(
            outer,
            text=f"drop plugin folders into  {PLUGIN_DIR}  "
                 f"and rescan — each needs a plugin.json manifest",
            bg=Palette.BG, fg=Palette.FG_DIM, font=theme.mono(8),
            anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 8))

        self.list_frame = tk.Frame(outer, bg=Palette.BG)
        self.list_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    def on_show(self) -> None:
        self._rescan()

    def _service(self):
        main = self._main()
        return getattr(main, "plugin_service", None) if main else None

    def _rescan(self) -> None:
        svc = self._service()
        if svc is None:
            return

        svc.scan()
        svc.apply_to_toolbox()

        # refresh templates too, so plugin templates appear immediately
        main = self._main()
        if main and hasattr(main, "reload_plugins"):
            main.reload_plugins()

        self._render(svc)

    def _render(self, svc) -> None:
        for child in self.list_frame.winfo_children():
            child.destroy()

        if not svc.plugins:
            self._empty_state()
            return

        for plugin in svc.plugins:
            self._plugin_card(plugin, svc)

    def _empty_state(self) -> None:
        box = tk.Frame(
            self.list_frame, bg=Palette.BG_SURFACE,
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        box.pack(fill="x", pady=4)

        tk.Label(
            box, text="◈  No plugins installed",
            bg=Palette.BG_SURFACE, fg=Palette.FG_MUTED,
            font=theme.ui(11, "bold"), anchor="w",
        ).pack(fill="x", padx=16, pady=(14, 2))

        tk.Label(
            box,
            text="Create a folder under plugins/ with a plugin.json "
                 "manifest and a templates/ subfolder, then hit Rescan.",
            bg=Palette.BG_SURFACE, fg=Palette.FG_DIM, font=theme.ui(9),
            anchor="w", justify="left", wraplength=560,
        ).pack(fill="x", padx=16, pady=(0, 14))

    def _plugin_card(self, plugin, svc) -> None:
        error = bool(plugin.error)

        card = tk.Frame(
            self.list_frame, bg=Palette.BG_SURFACE,
            highlightthickness=1,
            highlightbackground=Palette.RED if error else Palette.BORDER,
        )
        card.pack(fill="x", pady=4)

        top = tk.Frame(card, bg=Palette.BG_SURFACE)
        top.pack(fill="x", padx=16, pady=(12, 2))

        tk.Label(
            top, text=f"◈  {plugin.name}", bg=Palette.BG_SURFACE,
            fg=Palette.FG if plugin.enabled else Palette.FG_DIM,
            font=theme.ui(11, "bold"),
        ).pack(side="left")

        tk.Label(
            top, text=f"v{plugin.version} · {plugin.author}",
            bg=Palette.BG_SURFACE, fg=Palette.FG_DIM, font=theme.mono(8),
        ).pack(side="left", padx=(10, 0))

        # enable/disable toggle
        if not error:
            var = tk.BooleanVar(value=plugin.enabled)
            var.trace_add(
                "write",
                lambda *_, fn=plugin.folder_name, v=var:
                    self._toggle(fn, v.get()))
            ttk.Checkbutton(
                top, text="enabled", variable=var,
                bootstyle="success-round-toggle",
            ).pack(side="right")

        if error:
            tk.Label(
                card, text=f"⚠ {plugin.error}", bg=Palette.BG_SURFACE,
                fg=Palette.RED, font=theme.ui(9), anchor="w",
            ).pack(fill="x", padx=16, pady=(0, 12))
            return

        if plugin.description:
            tk.Label(
                card, text=plugin.description, bg=Palette.BG_SURFACE,
                fg=Palette.FG_MUTED, font=theme.ui(9), anchor="w",
                justify="left", wraplength=560,
            ).pack(fill="x", padx=16, pady=(0, 4))

        provides = plugin.provides
        tk.Label(
            card,
            text="provides: " + (", ".join(provides) if provides
                                 else "nothing recognized"),
            bg=Palette.BG_SURFACE,
            fg=Palette.GREEN if provides else Palette.FG_DIM,
            font=theme.mono(8), anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 12))

    def _toggle(self, folder_name: str, enabled: bool) -> None:
        svc = self._service()
        if svc is None:
            return
        svc.set_enabled(folder_name, enabled)
        svc.apply_to_toolbox()
        main = self._main()
        if main and hasattr(main, "reload_plugins"):
            main.reload_plugins()
        status = "enabled" if enabled else "disabled"
        if main:
            main.status_bar.set_status(f"Plugin {folder_name} {status}")
