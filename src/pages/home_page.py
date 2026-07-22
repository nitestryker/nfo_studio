"""
home_page.py

Landing page for NFO Studio.

Box-drawing hero logo, quick-action cards, and recent projects.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from pathlib import Path

from src.app import theme
from src.app.theme import Palette
from src.pages.base_page import BasePage

LOGO = """\
╔╗╔╔═╗╔═╗  ╔═╗╔╦╗╦ ╦╔╦╗╦╔═╗
║║║╠╣ ║ ║  ╚═╗ ║ ║ ║ ║║║║ ║
╝╚╝╚  ╚═╝  ╚═╝ ╩ ╚═╝═╩╝╩╚═╝"""

TAGLINE = "░▒▓ RETRO SCENE NFO CREATION SUITE ▓▒░"


class ActionCard(tk.Frame):
    """Clickable quick-action card with hover glow."""

    def __init__(self, parent, icon: str, title: str,
                 subtitle: str, accent: str, command) -> None:
        super().__init__(
            parent,
            bg=Palette.BG_SURFACE,
            highlightthickness=1,
            highlightbackground=Palette.BORDER,
        )

        self.accent = accent
        self.command = command

        pad = tk.Frame(self, bg=Palette.BG_SURFACE)
        pad.pack(fill="both", expand=True, padx=16, pady=14)

        self.icon_label = tk.Label(
            pad, text=icon, bg=Palette.BG_SURFACE, fg=accent,
            font=theme.mono(16, "bold"), anchor="w",
        )
        self.icon_label.pack(anchor="w")

        self.title_label = tk.Label(
            pad, text=title, bg=Palette.BG_SURFACE, fg=Palette.FG,
            font=theme.ui(11, "bold"), anchor="w",
        )
        self.title_label.pack(anchor="w", pady=(8, 2))

        self.subtitle_label = tk.Label(
            pad, text=subtitle, bg=Palette.BG_SURFACE, fg=Palette.FG_MUTED,
            font=theme.ui(9), anchor="w", justify="left", wraplength=200,
        )
        self.subtitle_label.pack(anchor="w")

        for w in (self, pad, self.icon_label,
                  self.title_label, self.subtitle_label):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", lambda e: self.command())
            w.configure(cursor="hand2")

    def _on_enter(self, _event) -> None:
        self.configure(highlightbackground=self.accent)

    def _on_leave(self, _event) -> None:
        self.configure(highlightbackground=Palette.BORDER)


class HomePage(BasePage):
    """Landing page."""

    PAGE_TITLE = "Home"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        center = tk.Frame(outer, bg=Palette.BG)
        center.place(relx=0.5, rely=0.44, anchor="center")

        # -- Hero -----------------------------------------------------------
        tk.Label(
            center, text=LOGO, bg=Palette.BG, fg=Palette.GREEN,
            font=theme.mono(14, "bold"), justify="center",
        ).pack()

        tk.Label(
            center, text=TAGLINE, bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.mono(9), pady=6,
        ).pack()

        # -- Quick actions --------------------------------------------------
        cards = tk.Frame(center, bg=Palette.BG)
        cards.pack(pady=(24, 0))

        nav = self._navigate

        specs = [
            ("✎", "Composer", "Fill in release info and\ngenerate from a template",
             Palette.CYAN, lambda: nav("composer")),
            ("▤", "Builder", "Assemble an NFO section\nby section, block by block",
             Palette.MAGENTA, lambda: nav("builder")),
            ("▸", "Open Project", "Continue where you\nleft off",
             Palette.GREEN, self._open_project),
        ]

        for i, (icon, title, sub, accent, cmd) in enumerate(specs):
            card = ActionCard(cards, icon, title, sub, accent, cmd)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            cards.columnconfigure(i, weight=1, uniform="cards")

        # -- Recent projects + files ----------------------------------------
        recent = tk.Frame(center, bg=Palette.BG)
        recent.pack(fill="x", pady=(24, 0))

        self._recent_header(recent, "RECENT PROJECTS")
        self.project_list = tk.Frame(recent, bg=Palette.BG)
        self.project_list.pack(fill="x", pady=(6, 0))

        self._recent_header(recent, "RECENT FILES", pad_top=14)
        self.recent_list = tk.Frame(recent, bg=Palette.BG)
        self.recent_list.pack(fill="x", pady=(6, 0))

        self._populate_recent()

    def _recent_header(self, parent, text: str, pad_top: int = 0) -> None:
        header = tk.Frame(parent, bg=Palette.BG)
        header.pack(fill="x", pady=(pad_top, 0))

        tk.Label(
            header, text=f"─ {text} ", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(8, "bold"),
        ).pack(side="left")

        tk.Frame(header, bg=Palette.BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=1)

    def _open_project(self) -> None:
        main = self._main_window()
        if main is not None:
            main.open_project()

    def on_show(self) -> None:
        """Refresh the recent list every time the page is shown."""
        self._populate_recent()

    def _populate_recent(self) -> None:
        for holder in (self.project_list, self.recent_list):
            for child in holder.winfo_children():
                child.destroy()

        main = self._main_window()
        projects = main.get_recent_projects() if main else []
        files = main.get_recent_files() if main else []

        if not projects:
            tk.Label(
                self.project_list,
                text="No projects yet — build one in Builder mode",
                bg=Palette.BG, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(anchor="w")
        for path in projects[:4]:
            self._recent_row(path, self.project_list, is_project=True)

        if not files:
            tk.Label(
                self.recent_list, text="No recent files yet",
                bg=Palette.BG, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(anchor="w")
        for path in files[:4]:
            self._recent_row(path, self.recent_list, is_project=False)

    def _recent_row(self, path: str, holder=None,
                    is_project: bool = False) -> None:
        holder = holder if holder is not None else self.recent_list
        row = tk.Frame(holder, bg=Palette.BG)
        row.pack(fill="x", pady=1)

        arrow = tk.Label(
            row, text="▣" if is_project else "▸", bg=Palette.BG,
            fg=Palette.MAGENTA if is_project else Palette.FG_DIM,
            font=theme.mono(9),
        )
        arrow.pack(side="left")

        name = tk.Label(
            row, text=Path(path).name, bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.mono(9), anchor="w", cursor="hand2",
        )
        name.pack(side="left", padx=(6, 8))

        folder = tk.Label(
            row, text=str(Path(path).parent), bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.ui(8), anchor="w",
        )
        folder.pack(side="left")

        def enter(_e, n=name, a=arrow):
            n.configure(fg=Palette.CYAN)
            a.configure(fg=Palette.CYAN)

        def leave(_e, n=name, a=arrow):
            n.configure(fg=Palette.FG_MUTED)
            a.configure(fg=Palette.FG_DIM)

        for w in (row, arrow, name, folder):
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", lambda e, p=path, proj=is_project:
                   self._open_recent(p, proj))

    def _open_recent(self, path: str, is_project: bool = False) -> None:
        main = self._main_window()
        if main is None:
            return
        if is_project:
            main.open_project_path(path)
        else:
            main.open_recent(path)

    def _main_window(self):
        return getattr(self.winfo_toplevel(), "main_window", None)

    def _navigate(self, page: str) -> None:
        main = self._main_window()
        if main is not None:
            main.show_page(page)
