"""
builder_page.py

Builder mode — assemble an NFO block by block.

Layout
------
Top    : project name + NEW / OPEN / SAVE / SEND TO EDITOR
Left   : block stack — add, select, toggle, reorder (▲▼), delete
Middle : editor for the selected block (built from its param spec)
Right  : live assembled preview

Projects save as .nfoproj JSON and appear in Home's Recent Projects.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.models.block import BLOCK_TYPES, Block
from src.pages.tool_page import ToolPage
from src.services.project_service import (
    PROJECT_EXTENSION,
    BuilderProject,
    ProjectError,
)

PROJECT_FILETYPES = [("NFO Studio projects", f"*{PROJECT_EXTENSION}"),
                     ("All files", "*.*")]


class BlockRow(tk.Frame):
    """One block entry in the stack list."""

    def __init__(self, parent, block: Block, page) -> None:
        super().__init__(parent, bg=Palette.BG_SIDEBAR)

        self.block = block
        self.page = page
        self.selected = False

        self.accent = tk.Frame(self, bg=Palette.BG_SIDEBAR, width=3)
        self.accent.pack(side="left", fill="y")

        self.icon = tk.Label(
            self, text=block.icon, bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_MUTED, font=theme.mono(10), width=2,
        )
        self.icon.pack(side="left", padx=(6, 0))

        body = tk.Frame(self, bg=Palette.BG_SIDEBAR)
        body.pack(side="left", fill="x", expand=True, pady=4)

        self.name = tk.Label(
            body, text=block.type_name, bg=Palette.BG_SIDEBAR,
            fg=Palette.FG, font=theme.ui(9, "bold"), anchor="w",
        )
        self.name.pack(anchor="w")

        self.info = tk.Label(
            body, text=block.summary(), bg=Palette.BG_SIDEBAR,
            fg=Palette.FG_MUTED, font=theme.ui(8), anchor="w",
        )
        self.info.pack(anchor="w")

        # controls: enable toggle, up, down, delete
        controls = tk.Frame(self, bg=Palette.BG_SIDEBAR)
        controls.pack(side="right", padx=(0, 4))

        self.toggle = self._mini(controls, "●" if block.enabled else "○",
                                 Palette.GREEN if block.enabled
                                 else Palette.FG_DIM,
                                 lambda: page.toggle_block(block.id))
        self._mini(controls, "▲", Palette.FG_DIM,
                   lambda: page.move_block(block.id, -1))
        self._mini(controls, "▼", Palette.FG_DIM,
                   lambda: page.move_block(block.id, +1))
        self._mini(controls, "✕", Palette.FG_DIM,
                   lambda: page.delete_block(block.id), hover=Palette.RED)

        for w in (self, body, self.icon, self.name, self.info):
            w.bind("<Button-1>", lambda e: page.select_block(block.id))
            w.bind("<Enter>", self._enter)
            w.bind("<Leave>", self._leave)
            w.configure(cursor="hand2")

    def _mini(self, parent, glyph, color, cmd, hover=None) -> tk.Label:
        btn = tk.Label(
            parent, text=glyph, bg=Palette.BG_SIDEBAR, fg=color,
            font=theme.ui(8), padx=3, cursor="hand2",
        )
        btn.pack(side="left")
        btn.bind("<Button-1>", lambda e: (cmd(), "break")[1])
        btn.bind("<Enter>", lambda e: btn.configure(
            fg=hover or Palette.CYAN))
        btn.bind("<Leave>", lambda e: btn.configure(fg=color))
        return btn

    def set_selected(self, selected: bool) -> None:
        self.selected = selected
        self._paint(False)

    def _enter(self, _e) -> None:
        self._paint(True)

    def _leave(self, _e) -> None:
        self._paint(False)

    def _paint(self, hover: bool) -> None:
        if self.selected:
            bg, accent = Palette.BG_SURFACE, Palette.CYAN
        elif hover:
            bg, accent = Palette.BG_RAISED, Palette.BG_RAISED
        else:
            bg, accent = Palette.BG_SIDEBAR, Palette.BG_SIDEBAR

        def repaint(widget):
            widget.configure(bg=bg)
            for child in widget.winfo_children():
                if child is not self.accent:
                    repaint(child)

        repaint(self)
        self.accent.configure(bg=accent)


class BuilderPage(ToolPage):
    """Block-by-block NFO assembly."""

    PAGE_TITLE = "Builder"

    def build(self) -> None:
        self.project = BuilderProject()
        self.selected_id: str | None = None
        self.rows: dict[str, BlockRow] = {}
        self._param_widgets: dict[str, object] = {}

        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        # ── Top bar ────────────────────────────────────────────────────
        header = self.tool_header(outer, "Builder")

        self.project_label = tk.Label(
            header, text="", bg=Palette.BG, fg=Palette.FG_MUTED,
            font=theme.mono(8),
        )
        self.project_label.pack(side="left", padx=(14, 0))

        self.action_button(
            header, "▸ SEND TO EDITOR", Palette.GREEN, self._send_to_editor,
        ).pack(side="right", padx=(8, 0))
        self.action_button(
            header, "SAVE", Palette.CYAN, self.save_project,
        ).pack(side="right", padx=(8, 0))
        self.action_button(
            header, "OPEN", Palette.FG, self.open_project_dialog,
        ).pack(side="right", padx=(8, 0))
        self.action_button(
            header, "NEW", Palette.FG, self.new_project,
        ).pack(side="right")

        # ── Columns ────────────────────────────────────────────────────
        body = tk.Frame(outer, bg=Palette.BG)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        # left: block stack
        stack_col = tk.Frame(body, bg=Palette.BG_SIDEBAR, width=250)
        stack_col.pack(side="left", fill="y")
        stack_col.pack_propagate(False)

        add_row = tk.Frame(stack_col, bg=Palette.BG_SIDEBAR)
        add_row.pack(fill="x", padx=8, pady=8)

        self.add_btn = tk.Label(
            add_row, text="+ ADD BLOCK", bg=Palette.BG_SURFACE,
            fg=Palette.GREEN, font=theme.mono(9, "bold"),
            padx=10, pady=5, cursor="hand2",
            highlightthickness=1, highlightbackground=Palette.BORDER,
        )
        self.add_btn.pack(fill="x")
        self.add_btn.bind("<Button-1>", self._show_add_menu)
        self.add_btn.bind("<Enter>", lambda e: self.add_btn.configure(
            highlightbackground=Palette.GREEN))
        self.add_btn.bind("<Leave>", lambda e: self.add_btn.configure(
            highlightbackground=Palette.BORDER))

        self.add_menu = tk.Menu(
            self, tearoff=False, bg=Palette.BG_SURFACE, fg=Palette.FG,
            activebackground=Palette.SELECT_BG,
            activeforeground=Palette.SELECT_FG,
            bd=0, relief="flat", font=theme.ui(9),
        )
        for type_id, spec in BLOCK_TYPES.items():
            self.add_menu.add_command(
                label=f"{spec['icon']}  {spec['name']}",
                command=lambda t=type_id: self.add_block(t),
            )

        self.stack_frame = tk.Frame(stack_col, bg=Palette.BG_SIDEBAR)
        self.stack_frame.pack(fill="both", expand=True, padx=4)

        tk.Frame(body, bg=Palette.BORDER, width=1).pack(side="left", fill="y")

        # middle: block editor
        self.editor_col = tk.Frame(body, bg=Palette.BG, width=310)
        self.editor_col.pack(side="left", fill="y", padx=(12, 12))
        self.editor_col.pack_propagate(False)

        # right: preview
        preview_col = tk.Frame(body, bg=Palette.BG)
        preview_col.pack(side="left", fill="both", expand=True)

        tk.Label(
            preview_col, text="─ ASSEMBLED PREVIEW ─", bg=Palette.BG,
            fg=Palette.FG_DIM, font=theme.mono(9, "bold"), anchor="w",
        ).pack(fill="x")

        self.preview = self.mono_preview(preview_col, size=8)
        self.preview.pack(fill="both", expand=True, pady=(4, 0))

        self._starter_project()
        self._refresh_all()

    ###########################################################################
    # Project lifecycle
    ###########################################################################

    def _starter_project(self) -> None:
        """A fresh project starts with a sensible block stack."""
        self.project = BuilderProject()
        self.project.add_block(Block.create("banner"))
        self.project.add_block(Block.create("divider"))
        self.project.add_block(Block.create("info"))
        self.project.add_block(Block.create("divider"))
        self.project.add_block(Block.create("text"))
        self.project.dirty = False
        self.selected_id = self.project.blocks[0].id

    def new_project(self) -> None:
        if not self._confirm_discard():
            return
        self._starter_project()
        self._refresh_all()
        self._status("New project")

    def open_project_dialog(self) -> None:
        if not self._confirm_discard():
            return

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(), title="Open Project",
            filetypes=PROJECT_FILETYPES,
        )
        if path:
            self.open_project_path(path, confirm=False)

    def open_project_path(self, path: str, confirm: bool = True) -> bool:
        """Open a .nfoproj (Home page / recent lists call this)."""
        if confirm and not self._confirm_discard():
            return False

        main = self._main()
        try:
            self.project = main.project_service.load(path)
        except ProjectError as exc:
            messagebox.showerror("Open failed", str(exc),
                                 parent=self.winfo_toplevel())
            return False

        self.selected_id = (self.project.blocks[0].id
                            if self.project.blocks else None)
        self._refresh_all()
        self._status(f"Opened {self.project.display_name}")
        return True

    def save_project(self) -> bool:
        main = self._main()

        path = None
        if self.project.path is None:
            path = filedialog.asksaveasfilename(
                parent=self.winfo_toplevel(), title="Save Project As",
                defaultextension=PROJECT_EXTENSION,
                initialfile=self.project.display_name,
                filetypes=PROJECT_FILETYPES,
            )
            if not path:
                return False
            self.project.name = Path(path).stem

        try:
            main.project_service.save(self.project, path)
        except ProjectError as exc:
            messagebox.showerror("Save failed", str(exc),
                                 parent=self.winfo_toplevel())
            return False

        self._refresh_header()
        self._status(f"Saved {self.project.display_name}")
        return True

    def _confirm_discard(self) -> bool:
        if not self.project.dirty:
            return True

        answer = messagebox.askyesnocancel(
            "Unsaved project",
            f"Save changes to {self.project.display_name}?",
            parent=self.winfo_toplevel(),
        )
        if answer is None:
            return False
        if answer:
            return self.save_project()
        return True

    ###########################################################################
    # Block operations
    ###########################################################################

    def add_block(self, block_type: str) -> None:
        block = Block.create(block_type)

        # insert after the selected block, else at the end
        index = None
        if self.selected_id:
            ids = [b.id for b in self.project.blocks]
            if self.selected_id in ids:
                index = ids.index(self.selected_id) + 1

        self.project.add_block(block, index)
        self.selected_id = block.id
        self._refresh_all()

    def delete_block(self, block_id: str) -> None:
        self.project.remove_block(block_id)
        if self.selected_id == block_id:
            self.selected_id = (self.project.blocks[0].id
                                if self.project.blocks else None)
        self._refresh_all()

    def move_block(self, block_id: str, delta: int) -> None:
        self.project.move_block(block_id, delta)
        self._refresh_all()

    def toggle_block(self, block_id: str) -> None:
        block = self.project.get_block(block_id)
        if block:
            block.enabled = not block.enabled
            self.project.dirty = True
            self._refresh_all()

    def select_block(self, block_id: str) -> None:
        self.selected_id = block_id
        for bid, row in self.rows.items():
            row.set_selected(bid == block_id)
        self._build_block_editor()

    def _show_add_menu(self, event) -> None:
        self.add_menu.tk_popup(
            self.add_btn.winfo_rootx(),
            self.add_btn.winfo_rooty() + self.add_btn.winfo_height(),
        )

    ###########################################################################
    # Block editor (middle column)
    ###########################################################################

    def _build_block_editor(self) -> None:
        for child in self.editor_col.winfo_children():
            child.destroy()
        self._param_widgets.clear()

        block = (self.project.get_block(self.selected_id)
                 if self.selected_id else None)

        if block is None:
            tk.Label(
                self.editor_col, text="add a block to get started",
                bg=Palette.BG, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(pady=40)
            return

        tk.Label(
            self.editor_col,
            text=f"{block.icon}  {block.type_name.upper()}",
            bg=Palette.BG, fg=Palette.CYAN,
            font=theme.mono(10, "bold"), anchor="w",
        ).pack(fill="x", pady=(2, 4))

        spec = BLOCK_TYPES[block.type]

        for param_id, label, kind, extra in spec["params"]:
            self.labeled(self.editor_col, label)
            value = block.params.get(param_id)

            if kind == "text":
                var = tk.StringVar(value=str(value or ""))
                var.trace_add("write", lambda *_,
                              p=param_id, v=var: self._set_param(p, v.get()))
                entry = self.styled_entry(self.editor_col, var)
                entry.pack(fill="x", ipady=4)
                entry._var = var

            elif kind == "multiline":
                widget = tk.Text(
                    self.editor_col, height=5, wrap="word",
                    font=theme.ui(10), bg=Palette.BG_INPUT, fg=Palette.FG,
                    insertbackground=Palette.CYAN, relief="flat",
                    highlightthickness=1,
                    highlightbackground=Palette.BORDER,
                    highlightcolor=Palette.BORDER_FOCUS, padx=8, pady=6,
                )
                widget.insert("1.0", str(value or ""))
                widget.bind(
                    "<KeyRelease>",
                    lambda e, p=param_id, w=widget:
                        self._set_param(p, w.get("1.0", "end-1c")))
                widget.pack(fill="x")

            elif kind == "int":
                var = tk.IntVar(value=int(value or 0))
                spin = ttk.Spinbox(
                    self.editor_col,
                    from_=extra.get("min", 0), to=extra.get("max", 999),
                    textvariable=var, font=theme.ui(9), width=8,
                    command=lambda p=param_id, v=var:
                        self._set_int_param(p, v),
                )
                spin.bind("<KeyRelease>", lambda e, p=param_id, v=var:
                          self._set_int_param(p, v))
                spin.pack(anchor="w")
                spin._var = var

            elif kind == "choice":
                options = extra["options"]()
                var = tk.StringVar(value=str(value or options[0]))
                combo = ttk.Combobox(
                    self.editor_col, textvariable=var, values=options,
                    state="readonly", font=theme.ui(9),
                )
                combo.bind("<<ComboboxSelected>>",
                           lambda e, p=param_id, v=var:
                               self._set_param(p, v.get()))
                combo.pack(fill="x")
                combo._var = var

            elif kind == "bool":
                var = tk.BooleanVar(value=bool(value))
                var.trace_add("write", lambda *_,
                              p=param_id, v=var: self._set_param(p, v.get()))
                ttk.Checkbutton(
                    self.editor_col, text="", variable=var,
                    bootstyle="primary-round-toggle",
                ).pack(anchor="w")

            elif kind == "align":
                row = tk.Frame(self.editor_col, bg=Palette.BG)
                row.pack(anchor="w")
                chips = {}

                def paint(active_mode):
                    for m, c in chips.items():
                        on = m == active_mode
                        c.configure(
                            bg=Palette.BG_RAISED if on else Palette.BG,
                            fg=Palette.CYAN if on else Palette.FG_DIM)

                for mode in ("left", "center", "right"):
                    chip = tk.Label(
                        row, text=mode.upper(), font=theme.mono(8, "bold"),
                        padx=8, pady=3, cursor="hand2",
                    )
                    chip.pack(side="left", padx=(0, 6))
                    chip.bind("<Button-1>", lambda e, p=param_id, m=mode,
                              paint=paint: (self._set_param(p, m), paint(m)))
                    chips[mode] = chip
                paint(str(value or "left"))

    def _set_param(self, param_id: str, value) -> None:
        block = self.project.get_block(self.selected_id)
        if block is None:
            return
        block.params[param_id] = value
        self.project.dirty = True
        self._refresh_stack(keep_editor=True)
        self._refresh_preview()
        self._refresh_header()

    def _set_int_param(self, param_id: str, var: tk.IntVar) -> None:
        try:
            self._set_param(param_id, int(var.get()))
        except (tk.TclError, ValueError):
            pass

    ###########################################################################
    # Refresh
    ###########################################################################

    def _refresh_all(self) -> None:
        self._refresh_stack()
        self._build_block_editor()
        self._refresh_preview()
        self._refresh_header()

    def _refresh_stack(self, keep_editor: bool = False) -> None:
        for child in self.stack_frame.winfo_children():
            child.destroy()
        self.rows.clear()

        for block in self.project.blocks:
            row = BlockRow(self.stack_frame, block, self)
            row.pack(fill="x", pady=1)
            row.set_selected(block.id == self.selected_id)
            self.rows[block.id] = row

        if not self.project.blocks:
            tk.Label(
                self.stack_frame, text="empty — add a block",
                bg=Palette.BG_SIDEBAR, fg=Palette.FG_DIM, font=theme.ui(9),
            ).pack(pady=16)

    def _refresh_preview(self) -> None:
        self.set_preview(self.preview, self.project.render())

    def _refresh_header(self) -> None:
        dirty = " ●" if self.project.dirty else ""
        self.project_label.configure(
            text=f"{self.project.display_name}{dirty}",
            fg=Palette.AMBER if self.project.dirty else Palette.FG_MUTED,
        )

    def _status(self, message: str) -> None:
        main = self._main()
        if main:
            main.status_bar.set_status(message)

    ###########################################################################
    # Output
    ###########################################################################

    def _send_to_editor(self) -> None:
        main = self._main()
        if main is None:
            return

        text = self.project.render()
        if not text.strip():
            self._status("Nothing to send yet")
            return

        if main.documents.load_generated(text):
            main.show_page("editor")
            self._status("Sent to editor — save as .nfo when ready")
