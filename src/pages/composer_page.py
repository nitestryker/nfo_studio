"""
composer_page.py

The Composer: fill in release info, pick a template, generate an NFO.

Layout
------
Top    : template selector + GENERATE button
Left   : scrollable form (built dynamically from the selected
         template's declared fields) + optional-section toggles
Right  : live preview that re-renders as you type

Generate hands the rendered NFO to the DocumentManager as a new
untitled document and jumps to the Editor for final tweaks.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.base_page import BasePage


class ComposerPage(BasePage):
    """Template-driven NFO composer."""

    PAGE_TITLE = "Composer"

    FORM_WIDTH = 420

    def build(self) -> None:
        self.template = None
        self.inputs: dict[str, tk.Entry | tk.Text] = {}
        self.section_vars: dict[str, tk.BooleanVar] = {}
        self._values_cache: dict[str, str] = {}   # survives template switch

        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        # ── Top bar ────────────────────────────────────────────────────
        top = tk.Frame(outer, bg=Palette.BG)
        top.pack(fill="x", padx=16, pady=(14, 8))

        tk.Label(
            top, text="COMPOSER", bg=Palette.BG, fg=Palette.CYAN,
            font=theme.mono(11, "bold"),
        ).pack(side="left")

        tk.Label(
            top, text="template:", bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.ui(9),
        ).pack(side="left", padx=(20, 6))

        self.template_var = tk.StringVar()
        self.template_combo = ttk.Combobox(
            top, textvariable=self.template_var,
            state="readonly", width=24, font=theme.ui(9),
        )
        self.template_combo.pack(side="left")
        self.template_combo.bind("<<ComboboxSelected>>",
                                 lambda e: self._on_template_picked())

        self.generate_button = tk.Label(
            top, text="▸ GENERATE", bg=Palette.BG_SURFACE,
            fg=Palette.GREEN, font=theme.mono(9, "bold"),
            padx=16, pady=6, cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        self.generate_button.pack(side="right")
        self.generate_button.bind("<Button-1>", lambda e: self._generate())
        self.generate_button.bind(
            "<Enter>", lambda e: self.generate_button.configure(
                highlightbackground=Palette.GREEN))
        self.generate_button.bind(
            "<Leave>", lambda e: self.generate_button.configure(
                highlightbackground=Palette.BORDER))

        # ── Body: form (left) + preview (right) ────────────────────────
        body = tk.Frame(outer, bg=Palette.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        form_holder = tk.Frame(body, bg=Palette.BG, width=self.FORM_WIDTH)
        form_holder.pack(side="left", fill="y")
        form_holder.pack_propagate(False)

        self.form_canvas = tk.Canvas(
            form_holder, bg=Palette.BG, highlightthickness=0, bd=0,
        )
        scrollbar = ttk.Scrollbar(
            form_holder, orient="vertical", command=self.form_canvas.yview,
        )
        self.form_canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.form_canvas.pack(side="left", fill="both", expand=True)

        self.form = tk.Frame(self.form_canvas, bg=Palette.BG)
        self._form_window = self.form_canvas.create_window(
            (0, 0), window=self.form, anchor="nw",
        )

        self.form.bind(
            "<Configure>",
            lambda e: self.form_canvas.configure(
                scrollregion=self.form_canvas.bbox("all")),
        )
        self.form_canvas.bind(
            "<Configure>",
            lambda e: self.form_canvas.itemconfigure(
                self._form_window, width=e.width),
        )
        self._bind_mousewheel(self.form_canvas)

        # preview
        preview_holder = tk.Frame(body, bg=Palette.BG)
        preview_holder.pack(side="left", fill="both", expand=True,
                            padx=(14, 0))

        tk.Label(
            preview_holder, text="─ LIVE PREVIEW ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"), anchor="w",
        ).pack(fill="x")

        self.preview = tk.Text(
            preview_holder, wrap="none", state="disabled",
            font=theme.mono(9), bg=Palette.BG_SURFACE, fg=Palette.GREEN,
            relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=Palette.BORDER,
            padx=12, pady=10,
        )
        self.preview.pack(fill="both", expand=True, pady=(4, 0))

    ###########################################################################
    # Access
    ###########################################################################

    def _main(self):
        return getattr(self.winfo_toplevel(), "main_window", None)

    def _service(self):
        main = self._main()
        return main.template_service if main else None

    ###########################################################################
    # Page lifecycle
    ###########################################################################

    def on_show(self) -> None:
        svc = self._service()
        if svc is None:
            return

        names = [t.name for t in svc.all()]
        self.template_combo.configure(values=names)

        if self.template is None and names:
            # default: last used template, else first
            main = self._main()
            default = main.settings.get("default_template", "") if main else ""
            last = main.settings.get("last_template", "") if main else ""
            template = svc.get(default) or svc.get(last) or svc.all()[0]
            self.select_template(template.id)

    def select_template(self, template_id: str) -> None:
        """Switch the form to a template (called by the gallery too)."""
        svc = self._service()
        if svc is None:
            return

        template = svc.get(template_id)
        if template is None:
            return

        self._store_values()          # keep anything already typed
        self.template = template
        self.template_var.set(template.name)
        self._build_form()
        self._update_preview()

    def _on_template_picked(self) -> None:
        svc = self._service()
        if svc is None:
            return
        for template in svc.all():
            if template.name == self.template_var.get():
                self.select_template(template.id)
                return

    ###########################################################################
    # Form building
    ###########################################################################

    def _build_form(self) -> None:
        for child in self.form.winfo_children():
            child.destroy()
        self.inputs.clear()
        self.section_vars.clear()

        svc = self._service()

        self._form_heading("RELEASE INFO")

        for field in self.template.fields:
            value = self._values_cache.get(
                field.id, svc.default_value(field.default))

            tk.Label(
                self.form, text=field.label.upper(), bg=Palette.BG,
                fg=Palette.FG_MUTED, font=theme.mono(8, "bold"), anchor="w",
            ).pack(fill="x", padx=(0, 16), pady=(8, 2))

            if field.multiline:
                widget = tk.Text(
                    self.form, height=3, wrap="word", font=theme.ui(10),
                    bg=Palette.BG_INPUT, fg=Palette.FG,
                    insertbackground=Palette.CYAN, relief="flat",
                    highlightthickness=1,
                    highlightbackground=Palette.BORDER,
                    highlightcolor=Palette.BORDER_FOCUS,
                    padx=8, pady=6,
                )
                widget.insert("1.0", value)
                widget.bind("<KeyRelease>",
                            lambda e: self._update_preview(), add="+")
            else:
                var = tk.StringVar(value=value)
                var.trace_add("write", lambda *_: self._update_preview())
                widget = tk.Entry(
                    self.form, textvariable=var, font=theme.ui(10),
                    bg=Palette.BG_INPUT, fg=Palette.FG,
                    insertbackground=Palette.CYAN, relief="flat",
                    highlightthickness=1,
                    highlightbackground=Palette.BORDER,
                    highlightcolor=Palette.BORDER_FOCUS,
                )
                widget._var = var          # keep a reference alive

            widget.pack(fill="x", padx=(0, 16),
                        ipady=4 if not field.multiline else 0)
            self.inputs[field.id] = widget

        optional = self.template.optional_sections()
        if optional:
            self._form_heading("SECTIONS")

            for section in optional:
                var = tk.BooleanVar(value=True)
                var.trace_add("write", lambda *_: self._update_preview())
                self.section_vars[section.id] = var

                check = ttk.Checkbutton(
                    self.form, text=section.label, variable=var,
                    bootstyle="primary-round-toggle",
                )
                check.pack(anchor="w", pady=3)

        tk.Frame(self.form, bg=Palette.BG, height=16).pack()

    def _form_heading(self, text: str) -> None:
        row = tk.Frame(self.form, bg=Palette.BG)
        row.pack(fill="x", padx=(0, 16), pady=(14, 2))

        tk.Label(
            row, text=f"─ {text} ", bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(8, "bold"),
        ).pack(side="left")
        tk.Frame(row, bg=Palette.BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=1)

    ###########################################################################
    # Values / rendering
    ###########################################################################

    def _collect_values(self) -> dict[str, str]:
        values: dict[str, str] = {}
        for field_id, widget in self.inputs.items():
            if isinstance(widget, tk.Text):
                values[field_id] = widget.get("1.0", "end-1c")
            else:
                values[field_id] = widget.get()
        return values

    def _store_values(self) -> None:
        if self.inputs:
            self._values_cache.update(self._collect_values())

    def _disabled_sections(self) -> set[str]:
        return {sid for sid, var in self.section_vars.items()
                if not var.get()}

    def _render(self) -> str:
        svc = self._service()
        if svc is None or self.template is None:
            return ""
        return svc.render(
            self.template, self._collect_values(),
            self._disabled_sections(),
        )

    def _update_preview(self) -> None:
        text = self._render()
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", text)
        self.preview.configure(state="disabled")

    ###########################################################################
    # Generate
    ###########################################################################

    def _generate(self) -> None:
        main = self._main()
        if main is None or self.template is None:
            return

        text = self._render()
        if not text.strip():
            main.status_bar.set_status("Nothing to generate yet")
            return

        self._store_values()
        main.settings.set("last_template", self.template.id)
        main.settings.save()

        if main.documents.load_generated(text):
            main.show_page("editor")
            main.status_bar.set_status(
                f"Generated from '{self.template.name}' — "
                f"save it when you're happy"
            )

    ###########################################################################
    # Mousewheel scrolling for the form
    ###########################################################################

    def _bind_mousewheel(self, canvas: tk.Canvas) -> None:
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
