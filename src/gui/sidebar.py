"""
sidebar.py

Navigation sidebar for NFO Studio.

Modern flat navigation rail: section headers in small monospace caps,
hover highlighting, and a cyan accent bar marking the active page.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette


class NavItem(tk.Frame):
    """A single flat navigation entry with hover + active states."""

    def __init__(self, parent, icon: str, text: str, page: str, on_click) -> None:
        super().__init__(parent, bg=Palette.BG_SIDEBAR)

        self.page = page
        self.on_click = on_click
        self.active = False

        # Accent bar on the left edge (visible when active)
        self.accent = tk.Frame(self, bg=Palette.BG_SIDEBAR, width=3)
        self.accent.pack(side="left", fill="y")

        self.icon_label = tk.Label(
            self,
            text=icon,
            bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_MUTED,
            font=theme.ui(10),
            width=3,
            anchor="center",
        )
        self.icon_label.pack(side="left", padx=(6, 0), pady=6)

        self.text_label = tk.Label(
            self,
            text=text,
            bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_MUTED,
            font=theme.ui(10),
            anchor="w",
        )
        self.text_label.pack(side="left", fill="x", expand=True, pady=6)

        for w in (self, self.icon_label, self.text_label, self.accent):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", lambda e: self.on_click(self.page))

    def set_active(self, active: bool) -> None:
        self.active = active
        self._apply_colors(hover=False)

    def _on_enter(self, _event) -> None:
        self._apply_colors(hover=True)

    def _on_leave(self, _event) -> None:
        self._apply_colors(hover=False)

    def _apply_colors(self, hover: bool) -> None:
        if self.active:
            bg = Palette.BG_SURFACE
            fg = Palette.FG
            accent = Palette.CYAN
            icon_fg = Palette.CYAN
        elif hover:
            bg = Palette.BG_RAISED
            fg = Palette.FG
            accent = bg
            icon_fg = Palette.FG
        else:
            bg = Palette.BG_SIDEBAR
            fg = Palette.FG_MUTED
            accent = bg
            icon_fg = Palette.FG_MUTED

        self.configure(bg=bg)
        self.accent.configure(bg=accent)
        self.icon_label.configure(bg=bg, fg=icon_fg)
        self.text_label.configure(bg=bg, fg=fg)


class Sidebar(ttk.Frame):
    """Application navigation sidebar."""

    WIDTH = 208

    SECTIONS = [
        (None, [
            ("⌂", "Home", "home"),
        ]),
        ("PROJECT", [
            ("✎", "Composer", "composer"),
            ("▤", "Builder", "builder"),
            ("▣", "Editor", "editor"),
        ]),
        ("TOOLS", [
            ("★", "Templates", "templates"),
            ("▚", "Banner Generator", "banner"),
            ("░", "ASCII Art", "ascii"),
            ("═", "Border Builder", "border"),
            ("⌨", "CP437 Char Map", "cp437"),
        ]),
        ("SYSTEM", [
            ("★", "Fun & Extras", "fun"),
            ("◈", "Plugins", "plugins"),
            ("⚙", "Settings", "settings"),
        ]),
    ]

    def __init__(self, parent: ttk.Widget, on_navigate) -> None:
        super().__init__(parent)

        self.on_navigate = on_navigate
        self.items: dict[str, NavItem] = {}
        self.active_page: str | None = None

        self.configure(width=self.WIDTH)
        self.pack_propagate(False)

        self._bg = tk.Frame(self, bg=Palette.BG_SIDEBAR)
        self._bg.pack(fill="both", expand=True)

        # Right border line separating sidebar from content
        tk.Frame(self, bg=Palette.BORDER, width=1).place(
            relx=1.0, rely=0, relheight=1.0, anchor="ne"
        )

        self._create_widgets()

    def set_active(self, page: str) -> None:
        """Highlight the active page."""
        if self.active_page and self.active_page in self.items:
            self.items[self.active_page].set_active(False)

        if page in self.items:
            self.items[page].set_active(True)
            self.active_page = page

    def _create_widgets(self) -> None:
        tk.Frame(self._bg, bg=Palette.BG_SIDEBAR, height=8).pack(fill="x")

        for section, entries in self.SECTIONS:
            if section:
                header_row = tk.Frame(self._bg, bg=Palette.BG_SIDEBAR)
                header_row.pack(fill="x", padx=12, pady=(14, 4))

                tk.Label(
                    header_row,
                    text=f"─ {section} ",
                    bg=Palette.BG_SIDEBAR,
                    fg=Palette.FG_DIM,
                    font=theme.mono(8, "bold"),
                    anchor="w",
                ).pack(side="left")

                tk.Frame(
                    header_row, bg=Palette.BORDER, height=1
                ).pack(side="left", fill="x", expand=True, pady=1)

            for icon, text, page in entries:
                item = NavItem(self._bg, icon, text, page, self._navigate)
                item.pack(fill="x", padx=6, pady=1)
                self.items[page] = item

    def _navigate(self, page: str) -> None:
        self.set_active(page)
        if callable(self.on_navigate):
            self.on_navigate(page)
