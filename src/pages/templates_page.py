"""
templates_page.py

Template gallery for NFO Studio.

Left  : searchable template list with favorite stars and filters
Right : live sample preview + template info + "Use in Composer"

Favorites and recently-used template ids persist in settings.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.base_page import BasePage


class TemplateRow(tk.Frame):
    """One template entry in the list."""

    def __init__(self, parent, template, favorite: bool,
                 on_select, on_star) -> None:
        super().__init__(parent, bg=Palette.BG_SIDEBAR)

        self.template = template
        self.on_select = on_select
        self.selected = False

        self.accent = tk.Frame(self, bg=Palette.BG_SIDEBAR, width=3)
        self.accent.pack(side="left", fill="y")

        body = tk.Frame(self, bg=Palette.BG_SIDEBAR)
        body.pack(side="left", fill="x", expand=True, padx=(8, 0), pady=5)

        self.name_label = tk.Label(
            body, text=template.name, bg=Palette.BG_SIDEBAR,
            fg=Palette.FG, font=theme.ui(10, "bold"), anchor="w",
        )
        self.name_label.pack(anchor="w")

        self.style_label = tk.Label(
            body, text=template.style, bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_MUTED, font=theme.ui(8), anchor="w",
        )
        self.style_label.pack(anchor="w")

        self.star = tk.Label(
            self, text="★" if favorite else "☆", bg=Palette.BG_SIDEBAR,
            fg=Palette.AMBER if favorite else Palette.FG_DIM,
            font=theme.ui(11), padx=10, cursor="hand2",
        )
        self.star.pack(side="right")
        self.star.bind("<Button-1>",
                       lambda e: on_star(self.template.id))

        for w in (self, body, self.name_label, self.style_label):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>",
                   lambda e: self.on_select(self.template.id))
            w.configure(cursor="hand2")

    def set_selected(self, selected: bool) -> None:
        self.selected = selected
        self._paint(hover=False)

    def _on_enter(self, _e) -> None:
        self._paint(hover=True)

    def _on_leave(self, _e) -> None:
        self._paint(hover=False)

    def _paint(self, hover: bool) -> None:
        if self.selected:
            bg, accent = Palette.BG_SURFACE, Palette.CYAN
        elif hover:
            bg, accent = Palette.BG_RAISED, Palette.BG_RAISED
        else:
            bg, accent = Palette.BG_SIDEBAR, Palette.BG_SIDEBAR

        for w in (self, self.name_label, self.style_label, self.star):
            w.configure(bg=bg)
        for child in self.winfo_children():
            if isinstance(child, tk.Frame) and child is not self.accent:
                child.configure(bg=bg)
                for sub in child.winfo_children():
                    sub.configure(bg=bg)
        self.accent.configure(bg=accent)


class TemplatesPage(BasePage):
    """Template gallery."""

    PAGE_TITLE = "Templates"

    def build(self) -> None:
        self.rows: dict[str, TemplateRow] = {}
        self.selected_id: str | None = None
        self._filter_favorites = False

        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        # ── Left column ────────────────────────────────────────────────
        left = tk.Frame(outer, bg=Palette.BG_SIDEBAR, width=290)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Frame(outer, bg=Palette.BORDER, width=1).pack(side="left", fill="y")

        head = tk.Frame(left, bg=Palette.BG_SIDEBAR)
        head.pack(fill="x", padx=12, pady=(14, 8))

        tk.Label(
            head, text="─ TEMPLATES ", bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_DIM, font=theme.mono(8, "bold"),
        ).pack(side="left")
        tk.Frame(head, bg=Palette.BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=1)

        # search box
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list())

        search = tk.Entry(
            left, textvariable=self.search_var,
            bg=Palette.BG_INPUT, fg=Palette.FG,
            insertbackground=Palette.CYAN, relief="flat",
            highlightthickness=1, highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS, font=theme.ui(10),
        )
        search.pack(fill="x", padx=12, ipady=5)

        # filter row
        filt = tk.Frame(left, bg=Palette.BG_SIDEBAR)
        filt.pack(fill="x", padx=12, pady=(6, 4))

        self.filter_all = self._filter_chip(filt, "ALL", True)
        self.filter_fav = self._filter_chip(filt, "★ FAVORITES", False)

        # list container
        self.list_frame = tk.Frame(left, bg=Palette.BG_SIDEBAR)
        self.list_frame.pack(fill="both", expand=True, pady=(4, 8))

        # ── Right column ───────────────────────────────────────────────
        right = tk.Frame(outer, bg=Palette.BG)
        right.pack(side="left", fill="both", expand=True)

        info = tk.Frame(right, bg=Palette.BG)
        info.pack(fill="x", padx=16, pady=(14, 8))

        self.title_label = tk.Label(
            info, text="TEMPLATES", bg=Palette.BG, fg=Palette.CYAN,
            font=theme.mono(11, "bold"), anchor="w",
        )
        self.title_label.pack(side="left")

        self.use_button = tk.Label(
            info, text="▸ USE IN COMPOSER", bg=Palette.BG_SURFACE,
            fg=Palette.GREEN, font=theme.mono(9, "bold"),
            padx=14, pady=6, cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        self.use_button.pack(side="right")
        self.use_button.bind("<Button-1>", lambda e: self._use_selected())
        self.use_button.bind("<Enter>", lambda e: self.use_button.configure(
            highlightbackground=Palette.GREEN))
        self.use_button.bind("<Leave>", lambda e: self.use_button.configure(
            highlightbackground=Palette.BORDER))

        self.desc_label = tk.Label(
            right, text="", bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.ui(9), anchor="w",
        )
        self.desc_label.pack(fill="x", padx=16)

        # preview
        self.preview = tk.Text(
            right, wrap="none", state="disabled", font=theme.mono(9),
            bg=Palette.BG_SURFACE, fg=Palette.GREEN,
            relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=Palette.BORDER,
            padx=12, pady=10,
        )
        self.preview.pack(fill="both", expand=True, padx=16, pady=(8, 16))

    ###########################################################################
    # Data access
    ###########################################################################

    def _main(self):
        return getattr(self.winfo_toplevel(), "main_window", None)

    def _service(self):
        main = self._main()
        return main.template_service if main else None

    def _settings(self):
        main = self._main()
        return main.settings if main else None

    def on_show(self) -> None:
        svc = self._service()
        if svc:
            svc.reload()
        self._refresh_list()

    ###########################################################################
    # Filter chips
    ###########################################################################

    def _filter_chip(self, parent, text: str, active: bool) -> tk.Label:
        chip = tk.Label(
            parent, text=text,
            bg=Palette.BG_RAISED if active else Palette.BG_SIDEBAR,
            fg=Palette.FG if active else Palette.FG_DIM,
            font=theme.mono(8, "bold"), padx=8, pady=3, cursor="hand2",
        )
        chip.pack(side="left", padx=(0, 6))
        chip.bind("<Button-1>", lambda e: self._set_filter(chip))
        return chip

    def _set_filter(self, chip: tk.Label) -> None:
        self._filter_favorites = chip is self.filter_fav
        for c, active in ((self.filter_all, not self._filter_favorites),
                          (self.filter_fav, self._filter_favorites)):
            c.configure(
                bg=Palette.BG_RAISED if active else Palette.BG_SIDEBAR,
                fg=Palette.FG if active else Palette.FG_DIM,
            )
        self._refresh_list()

    ###########################################################################
    # List
    ###########################################################################

    def _favorites(self) -> list[str]:
        settings = self._settings()
        return settings.get("favorite_templates", []) if settings else []

    def _refresh_list(self) -> None:
        for child in self.list_frame.winfo_children():
            child.destroy()
        self.rows.clear()

        svc = self._service()
        if svc is None:
            return

        query = self.search_var.get().strip().lower()
        favorites = self._favorites()

        shown = []
        for template in svc.all():
            if self._filter_favorites and template.id not in favorites:
                continue
            if query and query not in template.name.lower() \
                    and query not in template.style.lower():
                continue
            shown.append(template)

        if not shown:
            tk.Label(
                self.list_frame, text="no matching templates",
                bg=Palette.BG_SIDEBAR, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(pady=16)
            return

        for template in shown:
            row = TemplateRow(
                self.list_frame, template,
                favorite=template.id in favorites,
                on_select=self._select,
                on_star=self._toggle_favorite,
            )
            row.pack(fill="x", padx=6, pady=1)
            self.rows[template.id] = row

        # keep / establish a selection
        if self.selected_id not in self.rows:
            self.selected_id = shown[0].id
        self._select(self.selected_id)

    def _toggle_favorite(self, template_id: str) -> None:
        settings = self._settings()
        if settings is None:
            return

        favorites = list(settings.get("favorite_templates", []))
        if template_id in favorites:
            favorites.remove(template_id)
        else:
            favorites.append(template_id)

        settings.set("favorite_templates", favorites)
        settings.save()
        self._refresh_list()

    ###########################################################################
    # Selection / preview
    ###########################################################################

    def _select(self, template_id: str) -> None:
        svc = self._service()
        if svc is None:
            return

        template = svc.get(template_id)
        if template is None:
            return

        for tid, row in self.rows.items():
            row.set_selected(tid == template_id)
        self.selected_id = template_id

        self.title_label.configure(text=template.name.upper())
        self.desc_label.configure(
            text=f"{template.style}  ·  {template.width} cols  ·  "
                 f"{template.description}"
        )

        sample = svc.render_sample(template)
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", sample)
        self.preview.configure(state="disabled")

    def _use_selected(self) -> None:
        main = self._main()
        if main is None or self.selected_id is None:
            return

        composer = main.page_manager.pages.get("composer")
        if composer is not None:
            composer.select_template(self.selected_id)
        main.show_page("composer")
