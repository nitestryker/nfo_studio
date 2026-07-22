"""
titlebar.py

Custom title bar for NFO Studio.

The native OS title bar and menu bar are hidden (borderless window).
This widget replaces both:

    [logo] NFO STUDIO | File Edit View Templates Tools Help ... [-][□][x]

Features
--------
- Window dragging (click + drag anywhere on the empty bar area)
- Double-click to maximize / restore
- Integrated dropdown menus (modern app style, like VS Code)
- Minimize / maximize / close controls with hover states
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app.constants import APP_NAME
from src.app import theme
from src.app.theme import Palette


class TitleBar(ttk.Frame):
    """Custom draggable title bar with integrated menus and window controls."""

    HEIGHT = 36

    def __init__(self, parent: ttk.Widget, controller) -> None:
        """
        Parameters
        ----------
        controller
            Object exposing window actions:
            minimize_window(), toggle_maximize(), close_window(),
            start_move(event), on_move(event)
            and menu callbacks (menu_action(name)).
        """
        super().__init__(parent)

        self.controller = controller

        self.configure(height=self.HEIGHT)
        self.pack_propagate(False)

        self._create_widgets()
        self._bind_drag(self)

    ###########################################################################
    # Widgets
    ###########################################################################

    def _create_widgets(self) -> None:
        bg = Palette.BG_TITLEBAR

        self._bg_frame = tk.Frame(self, bg=bg)
        self._bg_frame.pack(fill="both", expand=True)
        self._bind_drag(self._bg_frame)

        # -- Logo / branding ------------------------------------------------
        self.logo = tk.Label(
            self._bg_frame,
            text="▓▒░",
            bg=bg,
            fg=Palette.GREEN,
            font=theme.mono(10, "bold"),
            padx=10,
        )
        self.logo.pack(side="left")
        self._bind_drag(self.logo)

        self.title_label = tk.Label(
            self._bg_frame,
            text=APP_NAME.upper(),
            bg=bg,
            fg=Palette.FG,
            font=theme.mono(10, "bold"),
        )
        self.title_label.pack(side="left", padx=(0, 14))
        self._bind_drag(self.title_label)

        # -- Menus ----------------------------------------------------------
        self._build_menus(bg)

        # -- Window controls (right side) -----------------------------------
        self.btn_close = self._control_button(
            "✕", hover_bg=Palette.RED, hover_fg="#ffffff",
            command=self._on_close,
        )
        self.btn_close.pack(side="right")

        self.btn_max = self._control_button(
            "□", hover_bg=Palette.BG_RAISED, hover_fg=Palette.FG,
            command=self._on_maximize,
        )
        self.btn_max.pack(side="right")

        self.btn_min = self._control_button(
            "—", hover_bg=Palette.BG_RAISED, hover_fg=Palette.FG,
            command=self._on_minimize,
        )
        self.btn_min.pack(side="right")

    def _control_button(self, glyph: str, hover_bg: str,
                        hover_fg: str, command) -> tk.Label:
        bg = Palette.BG_TITLEBAR

        btn = tk.Label(
            self._bg_frame,
            text=glyph,
            bg=bg,
            fg=Palette.FG_MUTED,
            font=theme.ui(10),
            width=5,
            pady=8,
        )

        btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg, fg=hover_fg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg, fg=Palette.FG_MUTED))
        btn.bind("<Button-1>", lambda e: command())

        return btn

    ###########################################################################
    # Menus
    ###########################################################################

    MENUS: dict[str, list[tuple[str, str, str] | None]] = {
        "File": [
            ("New", "new", "Ctrl+N"),
            ("Open...", "open", "Ctrl+O"),
            ("Open Project...", "open_project", ""),
            ("__RECENT__", "", ""),
            None,
            ("Save", "save", "Ctrl+S"),
            ("Save As...", "save_as", "Ctrl+Shift+S"),
            None,
            ("Export...", "export", "Ctrl+E"),
            None,
            ("Exit", "exit", ""),
        ],
        "Edit": [
            ("Undo", "undo", "Ctrl+Z"),
            ("Redo", "redo", "Ctrl+Y"),
            None,
            ("Cut", "cut", "Ctrl+X"),
            ("Copy", "copy", "Ctrl+C"),
            ("Paste", "paste", "Ctrl+V"),
            None,
            ("Copy All to Clipboard", "copy_all", "Ctrl+Shift+C"),
        ],
        "View": [
            ("Refresh", "refresh", ""),
        ],
        "Templates": [
            ("Template Manager", "template_manager", ""),
        ],
        "Tools": [
            ("Settings", "settings", ""),
        ],
        "Help": [
            ("About", "about", ""),
        ],
    }

    def _build_menus(self, bg: str) -> None:
        self._menu_buttons: list[tk.Label] = []

        for label, items in self.MENUS.items():
            menu = tk.Menu(
                self,
                tearoff=False,
                bg=Palette.BG_SURFACE,
                fg=Palette.FG,
                activebackground=Palette.SELECT_BG,
                activeforeground=Palette.SELECT_FG,
                bd=0,
                relief="flat",
                font=theme.ui(9),
            )

            for item in items:
                if item is None:
                    menu.add_separator()
                    continue

                text, action, accel = item

                if text == "__RECENT__":
                    self.recent_menu = tk.Menu(
                        menu, tearoff=False,
                        bg=Palette.BG_SURFACE, fg=Palette.FG,
                        activebackground=Palette.SELECT_BG,
                        activeforeground=Palette.SELECT_FG,
                        bd=0, relief="flat", font=theme.ui(9),
                    )
                    menu.add_cascade(label="Open Recent",
                                     menu=self.recent_menu)
                    self._file_menu = menu
                    continue

                menu.add_command(
                    label=text,
                    accelerator=accel or None,
                    command=lambda a=action: self.controller.menu_action(a),
                )

            btn = tk.Label(
                self._bg_frame,
                text=label,
                bg=bg,
                fg=Palette.FG_MUTED,
                font=theme.ui(9),
                padx=10,
                pady=8,
            )

            btn.bind("<Enter>", lambda e, b=btn: b.configure(
                bg=Palette.BG_RAISED, fg=Palette.FG))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(
                bg=Palette.BG_TITLEBAR, fg=Palette.FG_MUTED))
            btn.bind("<Button-1>", lambda e, m=menu, b=btn: self._post_menu(m, b))

            btn.pack(side="left")
            self._menu_buttons.append(btn)

    def _post_menu(self, menu: tk.Menu, button: tk.Label) -> None:
        if menu is getattr(self, "_file_menu", None):
            self._rebuild_recent_menu()

        x = button.winfo_rootx()
        y = button.winfo_rooty() + button.winfo_height()
        menu.tk_popup(x, y)

    def _rebuild_recent_menu(self) -> None:
        """Refresh the Open Recent submenu from the controller."""
        self.recent_menu.delete(0, "end")

        recents = self.controller.get_recent_files()

        if not recents:
            self.recent_menu.add_command(
                label="(no recent files)", state="disabled")
            return

        for path in recents:
            self.recent_menu.add_command(
                label=path,
                command=lambda p=path: self.controller.open_recent(p),
            )

    ###########################################################################
    # Window actions
    ###########################################################################

    def _on_close(self) -> None:
        self.controller.close_window()

    def _on_minimize(self) -> None:
        self.controller.minimize_window()

    def _on_maximize(self) -> None:
        self.controller.toggle_maximize()
        self.refresh_maximize_glyph()

    def refresh_maximize_glyph(self) -> None:
        """Swap between maximize / restore glyphs."""
        maximized = getattr(self.controller, "is_maximized", False)
        self.btn_max.configure(text="❐" if maximized else "□")

    ###########################################################################
    # Dragging
    ###########################################################################

    def _bind_drag(self, widget: tk.Widget) -> None:
        widget.bind("<ButtonPress-1>", self.controller.start_move)
        widget.bind("<B1-Motion>", self.controller.on_move)
        widget.bind("<Double-Button-1>", lambda e: self._on_maximize())
