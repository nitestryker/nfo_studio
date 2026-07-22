"""
tool_page.py

Shared base for the TOOLS pages (Banner, Char Map, Borders, ASCII Art).

Provides the common layout language — page header, styled controls,
green mono preview — and the two universal actions:

  insert_into_editor(text)  : insert at the editor's cursor and jump there
  copy_text(text)           : copy to the system clipboard
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.base_page import BasePage


class ToolPage(BasePage):
    """Base class for tool pages."""

    ###########################################################################
    # Access
    ###########################################################################

    def _main(self):
        return getattr(self.winfo_toplevel(), "main_window", None)

    ###########################################################################
    # Universal actions
    ###########################################################################

    def insert_into_editor(self, text: str) -> None:
        """Insert text at the editor cursor and switch to the Editor."""
        main = self._main()
        if main is None or not text:
            return

        main.documents.insert_at_cursor(text)
        main.show_page("editor")
        main.status_bar.set_status("Inserted into editor")

    def copy_text(self, text: str) -> None:
        main = self._main()
        if not text:
            return

        top = self.winfo_toplevel()
        top.clipboard_clear()
        top.clipboard_append(text)
        if main:
            main.status_bar.set_status("Copied to clipboard")

    ###########################################################################
    # Layout helpers
    ###########################################################################

    def tool_header(self, parent, title: str) -> tk.Frame:
        """Standard page header row; returns the row for extra widgets."""
        row = tk.Frame(parent, bg=Palette.BG)
        row.pack(fill="x", padx=16, pady=(14, 8))

        tk.Label(
            row, text=title.upper(), bg=Palette.BG, fg=Palette.CYAN,
            font=theme.mono(11, "bold"),
        ).pack(side="left")

        return row

    def action_button(self, parent, text: str,
                      color: str, command) -> tk.Label:
        """Flat bordered action button with hover glow."""
        btn = tk.Label(
            parent, text=text, bg=Palette.BG_SURFACE, fg=color,
            font=theme.mono(9, "bold"), padx=14, pady=6, cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>",
                 lambda e: btn.configure(highlightbackground=color))
        btn.bind("<Leave>",
                 lambda e: btn.configure(highlightbackground=Palette.BORDER))
        return btn

    def section_heading(self, parent, text: str) -> None:
        row = tk.Frame(parent, bg=parent.cget("bg"))
        row.pack(fill="x", pady=(12, 4))

        tk.Label(
            row, text=f"─ {text} ", bg=parent.cget("bg"),
            fg=Palette.FG_DIM, font=theme.mono(8, "bold"),
        ).pack(side="left")
        tk.Frame(row, bg=Palette.BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=1)

    def mono_preview(self, parent, size: int = 10) -> tk.Text:
        """Standard green-on-dark read-only preview."""
        preview = tk.Text(
            parent, wrap="none", state="disabled", font=theme.mono(size),
            bg=Palette.BG_SURFACE, fg=Palette.GREEN,
            relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=Palette.BORDER,
            padx=12, pady=10,
        )
        return preview

    def set_preview(self, preview: tk.Text, text: str) -> None:
        preview.configure(state="normal")
        preview.delete("1.0", "end")
        preview.insert("1.0", text)
        preview.configure(state="disabled")

    def styled_entry(self, parent, textvariable=None, **kw) -> tk.Entry:
        return tk.Entry(
            parent, textvariable=textvariable, font=theme.ui(10),
            bg=Palette.BG_INPUT, fg=Palette.FG,
            insertbackground=Palette.CYAN, relief="flat",
            highlightthickness=1, highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS, **kw,
        )

    def labeled(self, parent, text: str) -> None:
        tk.Label(
            parent, text=text.upper(), bg=parent.cget("bg"),
            fg=Palette.FG_MUTED, font=theme.mono(8, "bold"), anchor="w",
        ).pack(fill="x", pady=(8, 2))
