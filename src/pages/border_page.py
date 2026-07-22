"""
border_page.py

Border Builder + Divider Library.

Top    : box builder — style, width, height, optional title and
         interior text, live preview, insert/copy
Bottom : divider library — every divider pattern rendered at the
         chosen width; click to insert
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage
from src.services import ascii_toolbox as toolbox


class BorderPage(ToolPage):
    """Box and divider construction kit."""

    PAGE_TITLE = "Border Builder"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        header = self.tool_header(outer, "Border Builder")

        self.copy_btn = self.action_button(
            header, "COPY", Palette.CYAN,
            lambda: self.copy_text(self._current_box()))
        self.copy_btn.pack(side="right", padx=(8, 0))

        self.insert_btn = self.action_button(
            header, "▸ INSERT BOX", Palette.GREEN,
            lambda: self.insert_into_editor(self._current_box()))
        self.insert_btn.pack(side="right")

        body = tk.Frame(outer, bg=Palette.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        # ── Controls ───────────────────────────────────────────────────
        controls = tk.Frame(body, bg=Palette.BG, width=280)
        controls.pack(side="left", fill="y", padx=(0, 14))
        controls.pack_propagate(False)

        self.labeled(controls, "Border style")
        self.style_var = tk.StringVar(value="Double")
        style_combo = ttk.Combobox(
            controls, textvariable=self.style_var,
            values=list(toolbox.BORDER_STYLES), state="readonly",
            font=theme.ui(9),
        )
        style_combo.pack(fill="x")
        style_combo.bind("<<ComboboxSelected>>", lambda e: self._update())

        size_row = tk.Frame(controls, bg=Palette.BG)
        size_row.pack(fill="x", pady=(8, 0))

        left_col = tk.Frame(size_row, bg=Palette.BG)
        left_col.pack(side="left", padx=(0, 16))
        right_col = tk.Frame(size_row, bg=Palette.BG)
        right_col.pack(side="left")

        self.labeled(left_col, "Width")
        self.width_var = tk.IntVar(value=60)
        w_spin = ttk.Spinbox(
            left_col, from_=8, to=200, increment=2,
            textvariable=self.width_var, command=self._update,
            font=theme.ui(9), width=7)
        w_spin.pack(anchor="w")
        w_spin.bind("<KeyRelease>", lambda e: self._update())

        self.labeled(right_col, "Height")
        self.height_var = tk.IntVar(value=6)
        h_spin = ttk.Spinbox(
            right_col, from_=2, to=60,
            textvariable=self.height_var, command=self._update,
            font=theme.ui(9), width=7)
        h_spin.pack(anchor="w")
        h_spin.bind("<KeyRelease>", lambda e: self._update())

        self.labeled(controls, "Title (in top border)")
        self.title_var = tk.StringVar()
        self.title_var.trace_add("write", lambda *_: self._update())
        self.styled_entry(controls, self.title_var).pack(fill="x", ipady=4)

        self.labeled(controls, "Interior text")
        self.text_widget = tk.Text(
            controls, height=4, wrap="word", font=theme.ui(10),
            bg=Palette.BG_INPUT, fg=Palette.FG,
            insertbackground=Palette.CYAN, relief="flat",
            highlightthickness=1, highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS, padx=8, pady=6,
        )
        self.text_widget.pack(fill="x")
        self.text_widget.bind("<KeyRelease>", lambda e: self._update())

        # ── Right side: box preview + divider library ──────────────────
        right = tk.Frame(body, bg=Palette.BG)
        right.pack(side="left", fill="both", expand=True)

        tk.Label(
            right, text="─ BOX PREVIEW ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"), anchor="w",
        ).pack(fill="x")

        self.preview = self.mono_preview(right, size=9)
        self.preview.pack(fill="both", expand=True, pady=(4, 10))

        divider_head = tk.Frame(right, bg=Palette.BG)
        divider_head.pack(fill="x")
        tk.Label(
            divider_head, text="─ DIVIDER LIBRARY ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"),
        ).pack(side="left")
        tk.Label(
            divider_head, text="click to insert at cursor",
            bg=Palette.BG, fg=Palette.FG_DIM, font=theme.mono(8),
        ).pack(side="right")

        div_holder = tk.Frame(
            right, bg=Palette.BG_SURFACE,
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        div_holder.pack(fill="both", pady=(4, 0))

        self.divider_canvas = tk.Canvas(
            div_holder, bg=Palette.BG_SURFACE, highlightthickness=0,
            bd=0, height=170,
        )
        div_scroll = ttk.Scrollbar(
            div_holder, orient="vertical",
            command=self.divider_canvas.yview)
        self.divider_canvas.configure(yscrollcommand=div_scroll.set)

        div_scroll.pack(side="right", fill="y")
        self.divider_canvas.pack(side="left", fill="both", expand=True)

        self.divider_list = tk.Frame(self.divider_canvas,
                                     bg=Palette.BG_SURFACE)
        window = self.divider_canvas.create_window(
            (0, 0), window=self.divider_list, anchor="nw")

        self.divider_list.bind(
            "<Configure>",
            lambda e: self.divider_canvas.configure(
                scrollregion=self.divider_canvas.bbox("all")))
        self.divider_canvas.bind(
            "<Configure>",
            lambda e, w=window: self.divider_canvas.itemconfigure(
                w, width=e.width))

        self._build_dividers()
        self._update()

    ###########################################################################
    # Box
    ###########################################################################

    def _current_box(self) -> str:
        try:
            width = max(8, int(self.width_var.get()))
        except (tk.TclError, ValueError):
            width = 60
        try:
            height = max(2, int(self.height_var.get()))
        except (tk.TclError, ValueError):
            height = 6

        return toolbox.make_box(
            self.style_var.get(),
            width=width,
            height=height,
            title=self.title_var.get(),
            text=self.text_widget.get("1.0", "end-1c"),
        )

    def _update(self) -> None:
        self.set_preview(self.preview, self._current_box())

    ###########################################################################
    # Dividers
    ###########################################################################

    def _build_dividers(self) -> None:
        for name in toolbox.DIVIDERS:
            row = tk.Frame(self.divider_list, bg=Palette.BG_SURFACE)
            row.pack(fill="x", padx=8, pady=2)

            label = tk.Label(
                row, text=name, bg=Palette.BG_SURFACE,
                fg=Palette.FG_MUTED, font=theme.ui(8),
                width=14, anchor="w",
            )
            label.pack(side="left")

            sample = tk.Label(
                row, text=toolbox.make_divider(name, 46),
                bg=Palette.BG_SURFACE, fg=Palette.GREEN,
                font=theme.mono(9), anchor="w", cursor="hand2",
            )
            sample.pack(side="left", fill="x", expand=True)

            def enter(_e, s=sample):
                s.configure(fg=Palette.CYAN)

            def leave(_e, s=sample):
                s.configure(fg=Palette.GREEN)

            for w in (row, label, sample):
                w.bind("<Enter>", enter)
                w.bind("<Leave>", leave)
                w.bind("<Button-1>",
                       lambda e, n=name: self._insert_divider(n))

    def _insert_divider(self, name: str) -> None:
        try:
            width = max(8, int(self.width_var.get()))
        except (tk.TclError, ValueError):
            width = 80
        self.insert_into_editor(toolbox.make_divider(name, width) + "\n")
