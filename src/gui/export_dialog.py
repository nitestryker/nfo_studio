"""
export_dialog.py

Modal export dialog.

Lets the user choose a format, a preview theme (where relevant),
scanlines (PNG), whether to also drop a FILE_ID.DIZ alongside, then
pick a destination and export.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.services.export_service import (
    EXPORT_FORMATS,
    EXPORT_THEMES,
    ExportError,
    ExportService,
)


class ExportDialog(tk.Toplevel):
    """Format-picker export dialog."""

    def __init__(self, parent, text: str, default_name: str,
                 settings=None) -> None:
        super().__init__(parent)

        self.text = text
        self.default_name = default_name
        self.settings = settings
        self.service = ExportService()

        self.title("Export NFO")
        self.configure(bg=Palette.BG)
        self.resizable(False, False)
        self.transient(parent)

        self._build()
        self._center(parent)

        self.grab_set()
        self.focus_set()

    ###########################################################################
    # UI
    ###########################################################################

    def _build(self) -> None:
        wrap = tk.Frame(self, bg=Palette.BG, padx=20, pady=18)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap, text="EXPORT", bg=Palette.BG, fg=Palette.CYAN,
            font=theme.mono(12, "bold"),
        ).pack(anchor="w")
        tk.Label(
            wrap, text="choose a format and options",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
        ).pack(anchor="w", pady=(0, 12))

        # ── Format ─────────────────────────────────────────────────────
        self._heading(wrap, "FORMAT")

        self.format_var = tk.StringVar(value="nfo")
        self._format_meta = {f[0]: f for f in EXPORT_FORMATS}

        grid = tk.Frame(wrap, bg=Palette.BG)
        grid.pack(fill="x", pady=(2, 8))
        for i, (fid, label, ext, *_rest) in enumerate(EXPORT_FORMATS):
            rb = ttk.Radiobutton(
                grid, text=f"{label}  ({ext})", value=fid,
                variable=self.format_var, command=self._on_format_change,
                bootstyle="primary",
            )
            rb.grid(row=i // 2, column=i % 2, sticky="w",
                    padx=(0, 20), pady=2)

        # ── Options ────────────────────────────────────────────────────
        self.options = tk.Frame(wrap, bg=Palette.BG)
        self.options.pack(fill="x")

        self._heading(self.options, "THEME")
        self.theme_var = tk.StringVar(
            value=(self.settings.get("preview_theme", "DARK")
                   if self.settings else "DARK"))
        theme_row = tk.Frame(self.options, bg=Palette.BG)
        theme_row.pack(fill="x", pady=(2, 8))
        self.theme_combo = ttk.Combobox(
            theme_row, textvariable=self.theme_var,
            values=list(EXPORT_THEMES), state="readonly",
            font=theme.ui(9), width=12,
        )
        self.theme_combo.pack(side="left")

        self.scan_var = tk.BooleanVar(
            value=(self.settings.get("preview_scanlines", False)
                   if self.settings else False))
        self.scan_check = ttk.Checkbutton(
            self.options, text="CRT scanlines", variable=self.scan_var,
            bootstyle="primary-round-toggle",
        )
        self.scan_check.pack(anchor="w", pady=(0, 6))

        self.diz_var = tk.BooleanVar(value=False)
        self.diz_check = ttk.Checkbutton(
            wrap, text="Also write FILE_ID.DIZ alongside",
            variable=self.diz_var, bootstyle="primary-round-toggle",
        )
        self.diz_check.pack(anchor="w", pady=(4, 0))

        # ── Buttons ────────────────────────────────────────────────────
        btns = tk.Frame(wrap, bg=Palette.BG)
        btns.pack(fill="x", pady=(16, 0))

        self._button(btns, "EXPORT", Palette.GREEN, self._do_export
                     ).pack(side="right")
        self._button(btns, "CANCEL", Palette.FG_MUTED, self.destroy
                     ).pack(side="right", padx=(0, 8))

        self._on_format_change()

    def _heading(self, parent, text: str) -> None:
        row = tk.Frame(parent, bg=Palette.BG)
        row.pack(fill="x", pady=(6, 0))
        tk.Label(
            row, text=f"─ {text} ", bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(8, "bold"),
        ).pack(side="left")
        tk.Frame(row, bg=Palette.BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=1)

    def _button(self, parent, text, color, command) -> tk.Label:
        btn = tk.Label(
            parent, text=text, bg=Palette.BG_SURFACE, fg=color,
            font=theme.mono(9, "bold"), padx=16, pady=6, cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.configure(highlightbackground=color))
        btn.bind("<Leave>",
                 lambda e: btn.configure(highlightbackground=Palette.BORDER))
        return btn

    ###########################################################################
    # Behavior
    ###########################################################################

    def _on_format_change(self) -> None:
        meta = self._format_meta[self.format_var.get()]
        _id, _label, _ext, needs_theme, supports_scan, _cp = meta

        state = "readonly" if needs_theme else "disabled"
        self.theme_combo.configure(state=state)
        self.scan_check.configure(
            state="normal" if supports_scan else "disabled")

        # DIZ-alongside is redundant when exporting a DIZ itself
        self.diz_check.configure(
            state="disabled" if self.format_var.get() == "diz" else "normal")

    def _do_export(self) -> None:
        fid = self.format_var.get()
        meta = self._format_meta[fid]
        _id, label, ext, needs_theme, supports_scan, _cp = meta

        base = Path(self.default_name).stem or "output"
        path = filedialog.asksaveasfilename(
            parent=self, title=f"Export as {label}",
            defaultextension=ext, initialfile=f"{base}{ext}",
            filetypes=[(label, f"*{ext}"), ("All files", "*.*")],
        )
        if not path:
            return

        theme_name = self.theme_var.get()
        try:
            if fid == "nfo":
                self.service.export_nfo(self.text, path)
            elif fid == "txt":
                self.service.export_txt(self.text, path)
            elif fid == "png":
                self.service.export_png(self.text, path, theme_name,
                                        self.scan_var.get())
            elif fid == "pdf":
                self.service.export_pdf(self.text, path, theme_name)
            elif fid == "diz":
                self.service.export_diz(self.text, path)
            elif fid == "ans":
                self.service.export_ans(self.text, path, theme_name)

            extra = ""
            if self.diz_var.get() and fid != "diz":
                diz_path = Path(path).with_name("FILE_ID.DIZ")
                self.service.export_diz(self.text, diz_path)
                extra = " (+ FILE_ID.DIZ)"

        except ExportError as exc:
            messagebox.showerror("Export failed", str(exc), parent=self)
            return
        except Exception as exc:                       # noqa: BLE001
            messagebox.showerror("Export failed",
                                 f"Unexpected error: {exc}", parent=self)
            return

        self._result = f"Exported {Path(path).name}{extra}"
        self.destroy()

    def _center(self, parent) -> None:
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        x = px + (pw - w) // 2
        y = py + (ph - h) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
