"""
ascii_art_page.py

ASCII Art workbench — paste or import a block of art, clean it up
(align, pad, trim, CP437 scrub), then insert it into the editor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage
from src.services import ascii_toolbox as toolbox
from src.services.file_service import FileService, FileServiceError


class AsciiArtPage(ToolPage):
    """ASCII art import and cleanup."""

    PAGE_TITLE = "ASCII Art"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        header = self.tool_header(outer, "ASCII Art")

        self.copy_btn = self.action_button(
            header, "COPY", Palette.CYAN,
            lambda: self.copy_text(self._art()))
        self.copy_btn.pack(side="right", padx=(8, 0))

        self.insert_btn = self.action_button(
            header, "▸ INSERT INTO EDITOR", Palette.GREEN,
            lambda: self.insert_into_editor(self._art()))
        self.insert_btn.pack(side="right")

        # ── Toolbar row ────────────────────────────────────────────────
        bar = tk.Frame(outer, bg=Palette.BG)
        bar.pack(fill="x", padx=16, pady=(0, 6))

        self.action_button(
            bar, "⤓ IMPORT FILE", Palette.FG, self._import_file,
        ).pack(side="left")

        tk.Label(
            bar, text="width:", bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.ui(9),
        ).pack(side="left", padx=(16, 4))

        self.width_var = tk.IntVar(value=80)
        ttk.Spinbox(
            bar, from_=20, to=200, increment=5,
            textvariable=self.width_var, font=theme.ui(9), width=6,
        ).pack(side="left")

        for text, cmd in (
            ("⯇ ALIGN LEFT", lambda: self._apply_align("left")),
            ("◆ CENTER", lambda: self._apply_align("center")),
            ("ALIGN RIGHT ⯈", lambda: self._apply_align("right")),
            ("▭ PAD TO WIDTH", self._apply_pad),
            ("✂ TRIM", self._apply_trim),
        ):
            chip = tk.Label(
                bar, text=text, bg=Palette.BG_SURFACE, fg=Palette.FG_MUTED,
                font=theme.mono(8, "bold"), padx=8, pady=4, cursor="hand2",
                highlightthickness=1, highlightbackground=Palette.BORDER,
            )
            chip.pack(side="left", padx=(8, 0))
            chip.bind("<Button-1>", lambda e, c=cmd: c())
            chip.bind("<Enter>", lambda e, c=chip: c.configure(
                fg=Palette.CYAN, highlightbackground=Palette.CYAN))
            chip.bind("<Leave>", lambda e, c=chip: c.configure(
                fg=Palette.FG_MUTED, highlightbackground=Palette.BORDER))

        # ── Work area ──────────────────────────────────────────────────
        work = tk.Frame(outer, bg=Palette.BG)
        work.pack(fill="both", expand=True, padx=16, pady=(0, 6))

        self.text = tk.Text(
            work, wrap="none", undo=True, font=theme.mono(10),
            bg=Palette.BG_INPUT, fg=Palette.FG,
            insertbackground=Palette.CYAN,
            selectbackground=Palette.SELECT_BG,
            selectforeground=Palette.SELECT_FG,
            relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS,
            padx=10, pady=8,
        )
        xscroll = ttk.Scrollbar(work, orient="horizontal",
                                command=self.text.xview)
        yscroll = ttk.Scrollbar(work, orient="vertical",
                                command=self.text.yview)
        self.text.configure(xscrollcommand=xscroll.set,
                            yscrollcommand=yscroll.set)

        yscroll.pack(side="right", fill="y")
        xscroll.pack(side="bottom", fill="x")
        self.text.pack(side="left", fill="both", expand=True)

        self.text.bind("<KeyRelease>", lambda e: self._refresh_status(),
                       add="+")

        # ── Status line ────────────────────────────────────────────────
        self.status = tk.Label(
            outer, text="paste some art to get started",
            bg=Palette.BG, fg=Palette.FG_DIM, font=theme.mono(8),
            anchor="w",
        )
        self.status.pack(fill="x", padx=16, pady=(0, 12))

    ###########################################################################
    # Data
    ###########################################################################

    def _art(self) -> str:
        return self.text.get("1.0", "end-1c")

    def _set_art(self, art: str) -> None:
        self.text.delete("1.0", "end")
        self.text.insert("1.0", art)
        self._refresh_status()

    def _width(self) -> int:
        try:
            return max(20, int(self.width_var.get()))
        except (tk.TclError, ValueError):
            return 80

    ###########################################################################
    # Operations
    ###########################################################################

    def _apply_align(self, mode: str) -> None:
        art = self._art()
        if art.strip():
            self._set_art(toolbox.align_art(art, self._width(), mode))

    def _apply_pad(self) -> None:
        art = self._art()
        if art.strip():
            self._set_art(toolbox.pad_art(art, self._width()))

    def _apply_trim(self) -> None:
        art = self._art()
        if art.strip():
            self._set_art(toolbox.strip_blank_edges(art))

    def _import_file(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Import ASCII art",
            filetypes=[("Text / NFO / ASC", "*.txt *.nfo *.asc *.ans"),
                       ("All files", "*.*")],
        )
        if not path:
            return

        try:
            doc = FileService().open(path)
        except FileServiceError as exc:
            messagebox.showerror("Import failed", str(exc),
                                 parent=self.winfo_toplevel())
            return

        self._set_art(doc.content)

    ###########################################################################
    # Status / CP437 validation
    ###########################################################################

    def _refresh_status(self) -> None:
        art = self._art()
        if not art.strip():
            self.status.configure(text="paste some art to get started",
                                  fg=Palette.FG_DIM)
            return

        lines = art.split("\n")
        cols = max(len(line) for line in lines)

        problems = toolbox.find_non_cp437(art)
        if problems:
            line_no, ch = problems[0]
            self.status.configure(
                text=f"{cols}×{len(lines)}  ·  ⚠ {len(problems)} "
                     f"non-CP437 char(s) — first: {ch!r} on line "
                     f"{line_no} — these can't be saved in a .nfo",
                fg=Palette.AMBER,
            )
        else:
            self.status.configure(
                text=f"{cols}×{len(lines)}  ·  CP437-safe ✓",
                fg=Palette.FG_DIM,
            )
