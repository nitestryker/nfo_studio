"""
banner_page.py

Banner Generator — pyfiglet text banners with live preview.

Controls: text, font, width, alignment, letter spacing, caps,
random font. Output can be inserted at the editor cursor or copied.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage
from src.services import ascii_toolbox as toolbox


class BannerPage(ToolPage):
    """pyfiglet banner generator."""

    PAGE_TITLE = "Banner Generator"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        header = self.tool_header(outer, "Banner Generator")

        self.copy_btn = self.action_button(
            header, "COPY", Palette.CYAN,
            lambda: self.copy_text(self._current()))
        self.copy_btn.pack(side="right", padx=(8, 0))

        self.insert_btn = self.action_button(
            header, "▸ INSERT INTO EDITOR", Palette.GREEN,
            lambda: self.insert_into_editor(self._current()))
        self.insert_btn.pack(side="right")

        body = tk.Frame(outer, bg=Palette.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        # ── Controls column ────────────────────────────────────────────
        controls = tk.Frame(body, bg=Palette.BG, width=280)
        controls.pack(side="left", fill="y", padx=(0, 14))
        controls.pack_propagate(False)

        self.labeled(controls, "Banner text")
        self.text_var = tk.StringVar(value="MYTH")
        self.text_var.trace_add("write", lambda *_: self._update())
        self.styled_entry(controls, self.text_var).pack(fill="x", ipady=4)

        self.labeled(controls, "Font")
        self.fonts = toolbox.available_fonts() or ["standard"]
        self.font_var = tk.StringVar(value=self.fonts[0])
        self.font_combo = ttk.Combobox(
            controls, textvariable=self.font_var, values=self.fonts,
            state="readonly", font=theme.ui(9),
        )
        self.font_combo.pack(fill="x")
        self.font_combo.bind("<<ComboboxSelected>>",
                             lambda e: self._update())

        self.labeled(controls, "Width")
        self.width_var = tk.IntVar(value=80)
        width_spin = ttk.Spinbox(
            controls, from_=40, to=200, increment=5,
            textvariable=self.width_var, command=self._update,
            font=theme.ui(9), width=8,
        )
        width_spin.pack(anchor="w")
        width_spin.bind("<KeyRelease>", lambda e: self._update())

        self.labeled(controls, "Alignment")
        align_row = tk.Frame(controls, bg=Palette.BG)
        align_row.pack(anchor="w")

        self.align_var = tk.StringVar(value="left")
        self._align_chips = {}
        for mode, glyph in (("left", "⯇ LEFT"), ("center", "◆ CENTER"),
                            ("right", "RIGHT ⯈")):
            chip = tk.Label(
                align_row, text=glyph, font=theme.mono(8, "bold"),
                padx=8, pady=3, cursor="hand2",
            )
            chip.pack(side="left", padx=(0, 6))
            chip.bind("<Button-1>", lambda e, m=mode: self._set_align(m))
            self._align_chips[mode] = chip
        self._paint_align()

        self.labeled(controls, "Letter spacing")
        self.spacing_var = tk.IntVar(value=0)
        spacing_spin = ttk.Spinbox(
            controls, from_=0, to=3, textvariable=self.spacing_var,
            command=self._update, font=theme.ui(9), width=8,
        )
        spacing_spin.pack(anchor="w")

        self.caps_var = tk.BooleanVar(value=False)
        self.caps_var.trace_add("write", lambda *_: self._update())
        ttk.Checkbutton(
            controls, text="ALL CAPS", variable=self.caps_var,
            bootstyle="primary-round-toggle",
        ).pack(anchor="w", pady=(14, 0))

        random_btn = self.action_button(
            controls, "⚄ RANDOM FONT", Palette.MAGENTA, self._random)
        random_btn.pack(anchor="w", pady=(18, 0))

        self.font_info = tk.Label(
            controls, text="", bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(8), anchor="w", justify="left",
        )
        self.font_info.pack(fill="x", pady=(12, 0))

        # ── Preview ────────────────────────────────────────────────────
        preview_holder = tk.Frame(body, bg=Palette.BG)
        preview_holder.pack(side="left", fill="both", expand=True)

        tk.Label(
            preview_holder, text="─ PREVIEW ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"), anchor="w",
        ).pack(fill="x")

        self.preview = self.mono_preview(preview_holder, size=9)
        self.preview.pack(fill="both", expand=True, pady=(4, 0))

        self._update()

    ###########################################################################
    # Rendering
    ###########################################################################

    def _current(self) -> str:
        try:
            width = max(40, int(self.width_var.get()))
        except (tk.TclError, ValueError):
            width = 80

        try:
            spacing = max(0, min(3, int(self.spacing_var.get())))
        except (tk.TclError, ValueError):
            spacing = 0

        return toolbox.render_banner(
            self.text_var.get() or " ",
            font=self.font_var.get(),
            width=width,
            align=self.align_var.get(),
            spacing=spacing,
            caps=self.caps_var.get(),
        )

    def _update(self) -> None:
        banner = self._current()
        self.set_preview(self.preview, banner)

        lines = banner.split("\n")
        self.font_info.configure(
            text=f"font: {self.font_var.get()}\n"
                 f"size: {max(len(l) for l in lines)}×{len(lines)}"
        )

    def _set_align(self, mode: str) -> None:
        self.align_var.set(mode)
        self._paint_align()
        self._update()

    def _paint_align(self) -> None:
        for mode, chip in self._align_chips.items():
            active = mode == self.align_var.get()
            chip.configure(
                bg=Palette.BG_RAISED if active else Palette.BG,
                fg=Palette.CYAN if active else Palette.FG_DIM,
            )

    def _random(self) -> None:
        self.font_var.set(toolbox.random_font())
        self._update()
