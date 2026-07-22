"""
status_bar.py

Application status bar for NFO Studio.

Left:  status dot + message, then filename with dirty indicator.
Right: live info segments — cursor Ln/Col, canvas size (cols×rows),
       encoding — plus the resize grip for the borderless window.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette


class StatusBar(ttk.Frame):
    """Displays live application status information."""

    HEIGHT = 26

    def __init__(self, parent: ttk.Widget, resize_handler=None) -> None:
        super().__init__(parent)

        self.resize_handler = resize_handler

        self.configure(height=self.HEIGHT)
        self.pack_propagate(False)

        self._create_widgets()

    ###########################################################################
    # Public API
    ###########################################################################

    def set_status(self, message: str) -> None:
        """Update the status message."""
        self.status_label.configure(text=message)

    def clear_status(self) -> None:
        self.set_status("Ready")

    def set_file_info(self, name: str, dirty: bool) -> None:
        """Show the current filename and unsaved-changes indicator."""
        self.file_label.configure(
            text=f"● {name}" if dirty else name,
            fg=Palette.AMBER if dirty else Palette.FG_MUTED,
        )

    def set_cursor(self, line: int, col: int) -> None:
        self.cursor_label.configure(text=f"Ln {line}, Col {col}")

    def set_canvas(self, cols: int, rows: int) -> None:
        self.canvas_label.configure(text=f"{cols}×{rows}")

    def set_encoding(self, encoding: str) -> None:
        label = {"cp437": "CP437",
                 "utf-8": "UTF-8",
                 "utf-8-sig": "UTF-8 BOM"}.get(encoding, encoding.upper())
        self.encoding_label.configure(text=label)

    ###########################################################################
    # Widgets
    ###########################################################################

    def _create_widgets(self) -> None:
        bg = Palette.BG_TITLEBAR

        self._bg = tk.Frame(self, bg=bg)
        self._bg.pack(fill="both", expand=True)

        tk.Frame(self, bg=Palette.BORDER, height=1).place(
            relx=0, rely=0, relwidth=1.0
        )

        # -- Left: status dot + message + filename --------------------------
        tk.Label(
            self._bg, text="●", bg=bg, fg=Palette.GREEN,
            font=theme.ui(8),
        ).pack(side="left", padx=(10, 4))

        self.status_label = tk.Label(
            self._bg, text="Ready", bg=bg, fg=Palette.FG_MUTED,
            font=theme.ui(9), anchor="w",
        )
        self.status_label.pack(side="left")

        tk.Label(
            self._bg, text="│", bg=bg, fg=Palette.BORDER,
            font=theme.mono(8),
        ).pack(side="left", padx=8)

        self.file_label = tk.Label(
            self._bg, text="untitled.nfo", bg=bg, fg=Palette.FG_MUTED,
            font=theme.mono(8), anchor="w",
        )
        self.file_label.pack(side="left")

        # -- Right: resize grip + live segments -----------------------------
        self.grip = tk.Label(
            self._bg, text="◢", bg=bg, fg=Palette.FG_DIM,
            font=theme.ui(9), cursor="bottom_right_corner", padx=6,
        )
        self.grip.pack(side="right")

        if self.resize_handler is not None:
            self.grip.bind("<ButtonPress-1>", self.resize_handler.start_resize)
            self.grip.bind("<B1-Motion>", self.resize_handler.on_resize)

        self.encoding_label = self._segment("CP437")
        self.canvas_label = self._segment("0×0")
        self.cursor_label = self._segment("Ln 1, Col 1")

    def _segment(self, text: str) -> tk.Label:
        """Right-side info segment with a divider. Built right-to-left."""
        bg = Palette.BG_TITLEBAR

        label = tk.Label(
            self._bg, text=text, bg=bg, fg=Palette.FG_DIM,
            font=theme.mono(8),
        )
        label.pack(side="right", padx=(0, 6))

        tk.Label(
            self._bg, text="│", bg=bg, fg=Palette.BORDER,
            font=theme.mono(8),
        ).pack(side="right", padx=(0, 6))

        return label
