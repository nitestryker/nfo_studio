"""
fun_page.py

Fun & Extras — the personality features:

  - Taglines   : random BBS taglines, insert/copy/reroll
  - Randomizer : generate a full random release into the Composer
  - Gallery    : browse built-in classic NFO examples, open in editor
  - Cracktro   : generate a standalone animated HTML cracktro page
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.tool_page import ToolPage
from src.services import flavor_service as flavor


class FunPage(ToolPage):
    """Personality features hub."""

    PAGE_TITLE = "Fun & Extras"

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        self.tool_header(outer, "Fun & Extras")

        # tab chips
        tabs = tk.Frame(outer, bg=Palette.BG)
        tabs.pack(fill="x", padx=16, pady=(0, 8))

        self._tab_chips = {}
        self._active_tab = "taglines"
        for tab_id, label in (("taglines", "☺ TAGLINES"),
                              ("random", "⚄ RANDOMIZER"),
                              ("gallery", "▤ GALLERY"),
                              ("cracktro", "★ CRACKTRO")):
            chip = tk.Label(
                tabs, text=label, font=theme.mono(9, "bold"),
                padx=12, pady=5, cursor="hand2",
            )
            chip.pack(side="left", padx=(0, 6))
            chip.bind("<Button-1>", lambda e, t=tab_id: self._switch(t))
            self._tab_chips[tab_id] = chip

        self.panel = tk.Frame(outer, bg=Palette.BG)
        self.panel.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        self._switch("taglines")

    def _switch(self, tab_id: str) -> None:
        self._active_tab = tab_id
        for tid, chip in self._tab_chips.items():
            active = tid == tab_id
            chip.configure(
                bg=Palette.BG_RAISED if active else Palette.BG,
                fg=Palette.CYAN if active else Palette.FG_DIM,
            )

        for child in self.panel.winfo_children():
            child.destroy()

        {
            "taglines": self._build_taglines,
            "random": self._build_randomizer,
            "gallery": self._build_gallery,
            "cracktro": self._build_cracktro,
        }[tab_id]()

    ###########################################################################
    # Taglines
    ###########################################################################

    def _build_taglines(self) -> None:
        tk.Label(
            self.panel, text="Random BBS taglines & scene wisdom",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
        ).pack(anchor="w", pady=(0, 8))

        self.tagline_box = self.mono_preview(self.panel, size=11)
        self.tagline_box.pack(fill="both", expand=True)

        row = tk.Frame(self.panel, bg=Palette.BG)
        row.pack(fill="x", pady=(8, 0))

        self.action_button(row, "⚄ REROLL", Palette.MAGENTA,
                           self._reroll_taglines).pack(side="left")
        self.action_button(row, "▸ INSERT SELECTED", Palette.GREEN,
                           self._insert_tagline).pack(side="right")
        self.action_button(row, "COPY", Palette.CYAN,
                           lambda: self.copy_text(self._first_tagline())
                           ).pack(side="right", padx=(0, 8))

        self._reroll_taglines()

    def _reroll_taglines(self) -> None:
        lines = flavor.random_taglines(6)
        self.set_preview(self.tagline_box,
                         "\n".join(f"  {t}" for t in lines))

    def _first_tagline(self) -> str:
        return self.tagline_box.get("1.0", "end-1c").strip().split("\n")[0].strip()

    def _insert_tagline(self) -> None:
        self.insert_into_editor(self._first_tagline() + "\n")

    ###########################################################################
    # Randomizer
    ###########################################################################

    def _build_randomizer(self) -> None:
        tk.Label(
            self.panel,
            text="Roll a complete random release and send it to the "
                 "Composer with a random template.",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
            anchor="w", justify="left", wraplength=620,
        ).pack(anchor="w", pady=(0, 8))

        self.random_preview = self.mono_preview(self.panel, size=9)
        self.random_preview.pack(fill="both", expand=True)

        row = tk.Frame(self.panel, bg=Palette.BG)
        row.pack(fill="x", pady=(8, 0))

        self.action_button(row, "⚄ ROLL AGAIN", Palette.MAGENTA,
                           self._roll_random).pack(side="left")
        self.action_button(row, "▸ OPEN IN COMPOSER", Palette.GREEN,
                           self._send_random).pack(side="right")

        self._roll_random()

    def _roll_random(self) -> None:
        import random
        main = self._main()
        self._random_data = flavor.random_release_data()

        templates = main.template_service.all() if main else []
        if templates:
            self._random_template = random.choice(templates)
            rendered = main.template_service.render(
                self._random_template, self._random_data)
            head = (f"  template: {self._random_template.name}\n"
                    f"  group: {self._random_data['group']}   "
                    f"release: {self._random_data['release_name']} "
                    f"{self._random_data['version']}\n"
                    + "─" * 60 + "\n")
            self.set_preview(self.random_preview, head + rendered)
        else:
            self._random_template = None
            self.set_preview(self.random_preview, "no templates available")

    def _send_random(self) -> None:
        main = self._main()
        if main is None or not getattr(self, "_random_template", None):
            return

        composer = main.page_manager.pages.get("composer")
        if composer is not None:
            composer.select_template(self._random_template.id)
            # push the random values into the composer form
            for field_id, value in self._random_data.items():
                widget = composer.inputs.get(field_id)
                if widget is None:
                    continue
                if isinstance(widget, tk.Text):
                    widget.delete("1.0", "end")
                    widget.insert("1.0", value)
                elif hasattr(widget, "_var"):
                    widget._var.set(value)
            composer._update_preview()

        main.show_page("composer")
        main.status_bar.set_status("Random release loaded into Composer")

    ###########################################################################
    # Gallery
    ###########################################################################

    def _build_gallery(self) -> None:
        tk.Label(
            self.panel,
            text="Classic-style examples for reference. Open one in the "
                 "editor to study or remix it.",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        wrap = tk.Frame(self.panel, bg=Palette.BG)
        wrap.pack(fill="both", expand=True)

        # left: list
        left = tk.Frame(wrap, bg=Palette.BG_SIDEBAR, width=200)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        self._gallery = flavor.gallery()
        self._gallery_index = 0

        for i, example in enumerate(self._gallery):
            row = tk.Frame(left, bg=Palette.BG_SIDEBAR)
            row.pack(fill="x", padx=6, pady=1)
            name = tk.Label(
                row, text=example["title"], bg=Palette.BG_SIDEBAR,
                fg=Palette.FG, font=theme.ui(10, "bold"), anchor="w",
                cursor="hand2",
            )
            name.pack(fill="x", pady=(4, 0))
            style = tk.Label(
                row, text=example["style"], bg=Palette.BG_SIDEBAR,
                fg=Palette.FG_MUTED, font=theme.ui(8), anchor="w",
            )
            style.pack(fill="x")
            for w in (row, name, style):
                w.bind("<Button-1>", lambda e, idx=i: self._show_gallery(idx))
                w.configure(cursor="hand2")

        # right: preview + open
        right = tk.Frame(wrap, bg=Palette.BG)
        right.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.gallery_preview = self.mono_preview(right, size=10)
        self.gallery_preview.pack(fill="both", expand=True)

        self.action_button(right, "▸ OPEN IN EDITOR", Palette.GREEN,
                           self._open_gallery).pack(anchor="e", pady=(8, 0))

        self._show_gallery(0)

    def _show_gallery(self, index: int) -> None:
        self._gallery_index = index
        self.set_preview(self.gallery_preview,
                         self._gallery[index]["text"])

    def _open_gallery(self) -> None:
        text = self._gallery[self._gallery_index]["text"]
        main = self._main()
        if main and main.documents.load_generated(text):
            main.show_page("editor")
            main.status_bar.set_status("Opened gallery example")

    ###########################################################################
    # Cracktro
    ###########################################################################

    def _build_cracktro(self) -> None:
        tk.Label(
            self.panel,
            text="Generate a standalone animated HTML cracktro — "
                 "starfield, bouncing logo, and a sine-wave scroller.",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(9),
            anchor="w", justify="left", wraplength=620,
        ).pack(anchor="w", pady=(0, 8))

        form = tk.Frame(self.panel, bg=Palette.BG)
        form.pack(fill="x")

        self.labeled(form, "Group name")
        self.ck_group = tk.StringVar(value="MYTH")
        self.styled_entry(form, self.ck_group).pack(fill="x", ipady=4)

        self.labeled(form, "Release name")
        self.ck_release = tk.StringVar(value="Stellar Assault")
        self.styled_entry(form, self.ck_release).pack(fill="x", ipady=4)

        self.labeled(form, "Scroller text (blank = auto)")
        self.ck_scroll = tk.Text(
            form, height=3, wrap="word", font=theme.ui(10),
            bg=Palette.BG_INPUT, fg=Palette.FG,
            insertbackground=Palette.CYAN, relief="flat",
            highlightthickness=1, highlightbackground=Palette.BORDER,
            highlightcolor=Palette.BORDER_FOCUS, padx=8, pady=6,
        )
        self.ck_scroll.pack(fill="x")

        self.labeled(form, "Greets (blank = random)")
        self.ck_greets = tk.StringVar()
        self.styled_entry(form, self.ck_greets).pack(fill="x", ipady=4)

        info = tk.Label(
            self.panel,
            text="The generated .html is fully self-contained — open it "
                 "in any browser, no assets needed.",
            bg=Palette.BG, fg=Palette.FG_DIM, font=theme.mono(8),
            anchor="w", justify="left", wraplength=620,
        )
        info.pack(fill="x", pady=(12, 8))

        self.action_button(self.panel, "★ GENERATE CRACKTRO HTML",
                           Palette.GREEN, self._save_cracktro
                           ).pack(anchor="w")

    def _save_cracktro(self) -> None:
        html = flavor.make_cracktro(
            group=self.ck_group.get().strip() or "SCENE",
            release=self.ck_release.get().strip() or "Untitled",
            scroller=self.ck_scroll.get("1.0", "end-1c").strip(),
            greets=self.ck_greets.get().strip(),
        )

        group = (self.ck_group.get().strip() or "cracktro").lower()
        path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(), title="Save Cracktro",
            defaultextension=".html", initialfile=f"{group}_cracktro.html",
            filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
        )
        if not path:
            return

        try:
            Path(path).write_text(html, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc),
                                 parent=self.winfo_toplevel())
            return

        main = self._main()
        if main:
            main.status_bar.set_status(f"Cracktro saved: {Path(path).name}")
