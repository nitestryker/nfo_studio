"""
nfo_editor.py

Main text editor widget for NFO Studio.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette


class NFOEditor(ttk.Frame):
    """
    Main NFO editing widget.

    This widget is responsible only for creating the editor.
    The parent decides how it is laid out (pack/grid/place).
    """

    def __init__(self, parent: ttk.Widget) -> None:
        super().__init__(parent)

        self._create_widgets()
        self._configure_layout()
        self._bind_events()

    def get_text(self) -> str:
        """Return the current editor contents."""
        return self.text.get("1.0", "end-1c")

    def set_text(self, value: str) -> None:
        """Replace the editor contents."""
        self.clear()
        self.text.insert("1.0", value)

    def clear(self) -> None:
        """Clear the editor."""
        self.text.delete("1.0", "end")

    def append(self, value: str) -> None:
        """Append text to the end of the document."""
        self.text.insert("end", value)

    def focus_editor(self) -> None:
        """Give keyboard focus to the editor."""
        self.text.focus_set()

    def _create_widgets(self) -> None:
        self.text = tk.Text(
            self,
            wrap="none",
            undo=True,
            font=theme.mono(11),
            insertwidth=2,
            bg=Palette.BG_INPUT,
            fg=Palette.FG,
            insertbackground=Palette.CYAN,
            selectbackground=Palette.SELECT_BG,
            selectforeground=Palette.SELECT_FG,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS,
            padx=10,
            pady=8,
        )

        self.vertical_scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.text.yview,
        )

        self.horizontal_scrollbar = ttk.Scrollbar(
            self,
            orient="horizontal",
            command=self.text.xview,
        )

        self.text.configure(
            yscrollcommand=self.vertical_scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set,
        )

    def _configure_layout(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.text.grid(row=0, column=0, sticky="nsew")
        self.vertical_scrollbar.grid(row=0, column=1, sticky="ns")
        self.horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

    def _bind_events(self) -> None:
        self.focus_editor()
