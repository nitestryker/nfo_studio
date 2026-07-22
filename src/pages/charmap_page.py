"""
charmap_page.py

CP437 Character Map — every insertable CP437 character, organized into
curated groups. Click a character to insert it at the editor cursor.
A recently-used row (persisted) sits at the top.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage

MAX_RECENT = 16


def _cp(*byte_ranges) -> str:
    """Decode CP437 byte ranges into a character run."""
    out = []
    for spec in byte_ranges:
        if isinstance(spec, tuple):
            out.extend(bytes([b]).decode("cp437") for b in range(spec[0], spec[1] + 1))
        else:
            out.append(bytes([spec]).decode("cp437"))
    return "".join(out)


# Curated groups covering all printable CP437 (bytes 32-254).
GROUPS: list[tuple[str, str]] = [
    ("BOX · SINGLE",   "┌┬┐├┼┤└┴┘─│"),
    ("BOX · DOUBLE",   "╔╦╗╠╬╣╚╩╝═║"),
    ("BOX · MIXED",    "╒╤╕╞╪╡╘╧╛╓╥╖╟╫╢╙╨╜"),
    ("BLOCKS & SHADES", "░▒▓█▄▌▐▀■"),
    ("SYMBOLS",        "☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼"),
    ("ASCII",          _cp((33, 126))),
    ("INTERNATIONAL",  _cp((128, 165))),
    ("CURRENCY & MISC", _cp((166, 175)) + _cp((224, 254))),
]

# NOTE on SYMBOLS: in real CP437 those classic glyphs (☺♥♪►...) live at
# bytes 1-31, which are CONTROL CODES in a file. Python's cp437 codec
# (and therefore our file service) won't encode them, so they can be
# browsed here for reference but are flagged amber as not .nfo-safe.
UNSAFE_CHARS: set[str] = set()
for _ch in "☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼":
    try:
        if _ch.encode("cp437")[0] < 32:
            UNSAFE_CHARS.add(_ch)
    except UnicodeEncodeError:
        UNSAFE_CHARS.add(_ch)


class CharMapPage(ToolPage):
    """CP437 character picker."""

    PAGE_TITLE = "CP437 Char Map"

    COLS = 16

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        header = self.tool_header(outer, "CP437 Character Map")

        self.info_label = tk.Label(
            header, text="click a character to insert it at the cursor",
            bg=Palette.BG, fg=Palette.FG_DIM, font=theme.mono(8),
        )
        self.info_label.pack(side="right")

        # Scrollable grid area
        holder = tk.Frame(outer, bg=Palette.BG)
        holder.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        self.canvas = tk.Canvas(
            holder, bg=Palette.BG, highlightthickness=0, bd=0,
        )
        scrollbar = ttk.Scrollbar(
            holder, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.grid_frame = tk.Frame(self.canvas, bg=Palette.BG)
        self._window = self.canvas.create_window(
            (0, 0), window=self.grid_frame, anchor="nw")

        self.grid_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")))
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(self._window, width=e.width))
        self._bind_mousewheel()

        # recent row (rebuilt on show)
        self.recent_frame = tk.Frame(self.grid_frame, bg=Palette.BG)
        self.recent_frame.pack(fill="x")

        self._build_groups()
        self._rebuild_recent()

    def on_show(self) -> None:
        self._rebuild_recent()

    ###########################################################################
    # Grid building
    ###########################################################################

    def _build_groups(self) -> None:
        for name, chars in GROUPS:
            self.section_heading(self.grid_frame, name)

            grid = tk.Frame(self.grid_frame, bg=Palette.BG)
            grid.pack(anchor="w")

            for i, ch in enumerate(chars):
                self._char_cell(grid, ch, i // self.COLS, i % self.COLS)

    def _char_cell(self, parent, ch: str, row: int, col: int) -> tk.Label:
        unsafe = ch in UNSAFE_CHARS

        cell = tk.Label(
            parent, text=ch, width=3, pady=4,
            bg=Palette.BG_SURFACE,
            fg=Palette.AMBER if unsafe else Palette.FG,
            font=theme.mono(11),
            cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BG,
        )
        cell.grid(row=row, column=col, padx=1, pady=1)

        cell.bind("<Enter>", lambda e: (
            cell.configure(bg=Palette.BG_RAISED,
                           highlightbackground=Palette.CYAN),
            self._show_info(ch),
        ))
        cell.bind("<Leave>", lambda e: cell.configure(
            bg=Palette.BG_SURFACE, highlightbackground=Palette.BG))
        cell.bind("<Button-1>", lambda e: self._insert_char(ch))
        return cell

    def _show_info(self, ch: str) -> None:
        try:
            code = ch.encode("cp437")[0]
            hexpart = f"0x{code:02X} ({code})"
        except UnicodeEncodeError:
            hexpart = "not in CP437"

        warn = "  ⚠ control code — won't survive .nfo save" \
            if ch in UNSAFE_CHARS else ""
        self.info_label.configure(
            text=f"'{ch}'  ·  CP437 {hexpart}  ·  U+{ord(ch):04X}{warn}",
            fg=Palette.AMBER if ch in UNSAFE_CHARS else Palette.FG_DIM,
        )

    ###########################################################################
    # Recent row
    ###########################################################################

    def _settings(self):
        main = self._main()
        return main.settings if main else None

    def _rebuild_recent(self) -> None:
        for child in self.recent_frame.winfo_children():
            child.destroy()

        settings = self._settings()
        recent = settings.get("recent_chars", []) if settings else []

        self.section_heading(self.recent_frame, "RECENTLY USED")

        if not recent:
            tk.Label(
                self.recent_frame, text="nothing yet — click a character",
                bg=Palette.BG, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(anchor="w")
            return

        grid = tk.Frame(self.recent_frame, bg=Palette.BG)
        grid.pack(anchor="w")
        for i, ch in enumerate(recent[:MAX_RECENT]):
            self._char_cell(grid, ch, 0, i)

    def _insert_char(self, ch: str) -> None:
        main = self._main()
        if main is None:
            return

        main.documents.insert_at_cursor(ch)
        main.status_bar.set_status(f"Inserted '{ch}'")

        settings = self._settings()
        if settings is not None:
            recent = [c for c in settings.get("recent_chars", []) if c != ch]
            recent.insert(0, ch)
            settings.set("recent_chars", recent[:MAX_RECENT])
            settings.save()
        self._rebuild_recent()

    ###########################################################################
    # Scrolling
    ###########################################################################

    def _bind_mousewheel(self) -> None:
        canvas = self.canvas

        def on_wheel(event):
            delta = -1 if (getattr(event, "delta", 0) > 0
                           or getattr(event, "num", 0) == 4) else 1
            canvas.yview_scroll(delta, "units")

        canvas.bind("<Enter>", lambda e: (
            canvas.bind_all("<MouseWheel>", on_wheel),
            canvas.bind_all("<Button-4>", on_wheel),
            canvas.bind_all("<Button-5>", on_wheel),
        ))
        canvas.bind("<Leave>", lambda e: (
            canvas.unbind_all("<MouseWheel>"),
            canvas.unbind_all("<Button-4>"),
            canvas.unbind_all("<Button-5>"),
        ))
