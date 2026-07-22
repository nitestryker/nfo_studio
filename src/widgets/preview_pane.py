"""
preview_pane.py

DOS-style preview widget for NFO Studio.

Canvas-based renderer with the classic viewing experience:

  - four themes : Dark, DOS Blue, Green Mono, Amber CRT
  - CRT scanline overlay (dithered, toggleable)
  - 80-column guide line (toggleable)
  - zoom controls
  - all choices persisted in settings

Public API is unchanged from the old Text-based pane:
    update_preview(text), clear()
"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette

PAD = 12

THEMES: dict[str, dict[str, str]] = {
    "DARK": {
        "bg": Palette.BG_SURFACE,
        "fg": Palette.GREEN,
        "scan": "#000000",
        "guide": "#1d2635",
        "chip": Palette.GREEN,
    },
    "BLUE": {                      # classic DOS edit.com
        "bg": "#0000a8",
        "fg": "#fcfcfc",
        "scan": "#000040",
        "guide": "#3030c0",
        "chip": "#5555ff",
    },
    "GREEN": {                     # green phosphor monochrome
        "bg": "#031003",
        "fg": "#33ff33",
        "scan": "#000a00",
        "guide": "#0d360d",
        "chip": "#33ff33",
    },
    "AMBER": {                     # amber CRT
        "bg": "#100900",
        "fg": "#ffb000",
        "scan": "#0a0500",
        "guide": "#3d2a00",
        "chip": "#ffb000",
    },
}

MIN_ZOOM, MAX_ZOOM, DEFAULT_ZOOM = 6, 20, 10
SCANLINE_STEP = 3


class PreviewPane(ttk.Frame):
    """DOS-style read-only preview with themes, scanlines, and zoom."""

    def __init__(self, parent: ttk.Widget) -> None:
        super().__init__(parent)

        self._lines: list[str] = []
        self._render_job: str | None = None

        settings = self._settings()
        self.theme_name = (settings.get("preview_theme", "DARK")
                           if settings else "DARK")
        if self.theme_name not in THEMES:
            self.theme_name = "DARK"
        self.scanlines = bool(settings.get("preview_scanlines", False)) \
            if settings else False
        self.guide = bool(settings.get("preview_guide", False)) \
            if settings else False
        self.zoom = int(settings.get("preview_zoom", DEFAULT_ZOOM)) \
            if settings else DEFAULT_ZOOM
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, self.zoom))

        self._create_widgets()
        self._configure_layout()

    ###########################################################################
    # Public API
    ###########################################################################

    def update_preview(self, text: str) -> None:
        self._lines = text.split("\n")
        self._schedule_render()

    def clear(self) -> None:
        self.update_preview("")

    ###########################################################################
    # Settings access
    ###########################################################################

    def _settings(self):
        main = getattr(self.winfo_toplevel(), "main_window", None)
        return getattr(main, "settings", None) if main else None

    def _persist(self) -> None:
        settings = self._settings()
        if settings is None:
            return
        settings.set("preview_theme", self.theme_name)
        settings.set("preview_scanlines", self.scanlines)
        settings.set("preview_guide", self.guide)
        settings.set("preview_zoom", self.zoom)
        settings.save()

    ###########################################################################
    # Widgets
    ###########################################################################

    def _create_widgets(self) -> None:
        # ── header: title + controls ───────────────────────────────────
        self.header = tk.Frame(self, bg=Palette.BG)

        tk.Label(
            self.header, text="─ PREVIEW ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"),
        ).pack(side="left")

        # zoom controls (right side, right-to-left)
        self.zoom_in = self._chip("+", lambda: self._set_zoom(self.zoom + 1))
        self.zoom_in.pack(side="right")

        self.zoom_label = tk.Label(
            self.header, text="", bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(8),
        )
        self.zoom_label.pack(side="right", padx=2)

        self.zoom_out = self._chip("−", lambda: self._set_zoom(self.zoom - 1))
        self.zoom_out.pack(side="right")

        # scanlines + guide toggles
        self.guide_chip = self._chip("│80", self._toggle_guide)
        self.guide_chip.pack(side="right", padx=(8, 6))

        self.scan_chip = self._chip("▤ CRT", self._toggle_scanlines)
        self.scan_chip.pack(side="right")

        # theme chips
        self.theme_chips: dict[str, tk.Label] = {}
        for name in THEMES:
            chip = self._chip(name, lambda n=name: self._set_theme(n))
            chip.pack(side="right", padx=(0, 2))
            self.theme_chips[name] = chip

        # ── canvas ─────────────────────────────────────────────────────
        self.canvas = tk.Canvas(
            self, highlightthickness=1,
            highlightbackground=Palette.BORDER, bd=0,
        )

        self.vscroll = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview)
        self.hscroll = ttk.Scrollbar(
            self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.vscroll.set,
                              xscrollcommand=self.hscroll.set)

        self._bind_mousewheel()
        self._paint_controls()

    def _chip(self, text: str, command) -> tk.Label:
        chip = tk.Label(
            self.header, text=text, bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(8, "bold"), padx=5, pady=1, cursor="hand2",
        )
        chip.bind("<Button-1>", lambda e: command())
        return chip

    def _configure_layout(self) -> None:
        self.header.grid(row=0, column=0, columnspan=2,
                         sticky="ew", pady=(0, 4))
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.vscroll.grid(row=1, column=1, sticky="ns")
        self.hscroll.grid(row=2, column=0, sticky="ew")

        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

    ###########################################################################
    # Controls
    ###########################################################################

    def _set_theme(self, name: str) -> None:
        self.theme_name = name
        self._persist()
        self._paint_controls()
        self._schedule_render()

    def _toggle_scanlines(self) -> None:
        self.scanlines = not self.scanlines
        self._persist()
        self._paint_controls()
        self._schedule_render()

    def _toggle_guide(self) -> None:
        self.guide = not self.guide
        self._persist()
        self._paint_controls()
        self._schedule_render()

    def _set_zoom(self, value: int) -> None:
        self.zoom = max(MIN_ZOOM, min(MAX_ZOOM, value))
        self._persist()
        self._paint_controls()
        self._schedule_render()

    def _paint_controls(self) -> None:
        for name, chip in self.theme_chips.items():
            active = name == self.theme_name
            chip.configure(
                bg=Palette.BG_RAISED if active else Palette.BG,
                fg=THEMES[name]["chip"] if active else Palette.FG_DIM,
            )

        self.scan_chip.configure(
            bg=Palette.BG_RAISED if self.scanlines else Palette.BG,
            fg=Palette.CYAN if self.scanlines else Palette.FG_DIM,
        )
        self.guide_chip.configure(
            bg=Palette.BG_RAISED if self.guide else Palette.BG,
            fg=Palette.CYAN if self.guide else Palette.FG_DIM,
        )
        self.zoom_label.configure(text=f"{self.zoom}pt")

    ###########################################################################
    # Rendering
    ###########################################################################

    def _schedule_render(self) -> None:
        """Debounce re-renders (typing triggers one per keystroke)."""
        if self._render_job is not None:
            self.after_cancel(self._render_job)
        self._render_job = self.after(50, self._render)

    def _render(self) -> None:
        self._render_job = None

        colors = THEMES[self.theme_name]
        canvas = self.canvas
        canvas.delete("all")
        canvas.configure(bg=colors["bg"],
                         highlightbackground=Palette.BORDER)

        font = tkfont.Font(family=theme.mono()[0], size=self.zoom)
        char_w = font.measure("M")
        line_h = font.metrics("linespace")

        max_cols = max((len(line) for line in self._lines), default=0)
        width = PAD * 2 + max(max_cols, 80) * char_w
        height = PAD * 2 + max(1, len(self._lines)) * line_h

        # 80-column guide (under the text)
        if self.guide:
            gx = PAD + 80 * char_w
            canvas.create_line(gx, 0, gx, height,
                               fill=colors["guide"], width=1)

        # text
        for i, line in enumerate(self._lines):
            if not line:
                continue
            canvas.create_text(
                PAD, PAD + i * line_h, text=line, anchor="nw",
                font=font, fill=colors["fg"],
            )

        # scanlines (over the text, dithered for translucency)
        if self.scanlines:
            for y in range(0, int(height), SCANLINE_STEP):
                canvas.create_line(
                    0, y, width, y,
                    fill=colors["scan"], stipple="gray50",
                )

        canvas.configure(scrollregion=(0, 0, width, height))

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
