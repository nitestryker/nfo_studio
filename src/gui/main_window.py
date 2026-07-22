"""
main_window.py

Main application window for NFO Studio.

The window is borderless (native title bar + menu bar hidden) and is
framed by a custom TitleBar that handles dragging, menus, and window
controls. Layout:

    ┌───────────────────────────────────────────┐
    │ TitleBar (drag / menus / min-max-close)   │
    ├──────────┬────────────────────────────────┤
    │ Sidebar  │ Active page                    │
    ├──────────┴────────────────────────────────┤
    │ StatusBar                    (resize grip)│
    └───────────────────────────────────────────┘
"""

from __future__ import annotations

import sys
import tkinter as tk

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT

from src.app.constants import (
    FULL_APP_NAME,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.app.theme import Palette
from src.services.document_manager import DocumentManager
from src.services.template_service import TemplateService
from src.services.project_service import ProjectService
from src.services.plugin_service import PluginService
from src.gui.sidebar import Sidebar
from src.gui.status_bar import StatusBar
from src.gui.titlebar import TitleBar
from src.pages.page_manager import PageManager


class MainWindow:
    """Borderless main window with custom chrome."""

    def __init__(self, root: ttk.Window, settings) -> None:
        self.root = root
        self.settings = settings

        self.is_maximized = False
        self._normal_geometry: str | None = None
        self._drag_offset = (0, 0)

        # Services pages may reach for (via root.main_window).
        self.template_service = TemplateService()
        self.project_service = ProjectService(settings)
        self.plugin_service = PluginService(settings)
        self.plugin_service.apply_to_toolbox()
        self.template_service.dirs = [self.template_service.dirs[0]] + \
            self.plugin_service.template_dirs()
        self.template_service.reload()

        # Expose the controller BEFORE pages are built so page
        # callbacks can always find it.
        self.root.main_window = self

        self._configure_window()
        self._create_layout()
        self._bind_events()

    ###########################################################################
    # Window setup
    ###########################################################################

    def _configure_window(self) -> None:
        self.root.title(FULL_APP_NAME)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self._center_window()

        # Hide the native title bar / window frame.
        self.root.overrideredirect(True)

        # Borderless windows lose their taskbar entry on Windows;
        # restore it via the WS_EX_APPWINDOW extended style.
        if sys.platform == "win32":
            self.root.after(10, self._apply_windows_taskbar_fix)

        # Thin border around the whole window so it reads as a window
        # against other dark surfaces.
        self.root.configure(highlightthickness=1,
                            highlightbackground=Palette.BORDER,
                            highlightcolor=Palette.BORDER)

    def _center_window(self) -> None:
        # Clamp to the screen so the window (and its status bar) always
        # fits — e.g. the 1280x800 default is taller than a 1366x768
        # display.
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        w = min(WINDOW_WIDTH, sw - 20)
        h = min(WINDOW_HEIGHT, sh - 80)   # leave room for the taskbar

        x = (sw - w) // 2
        y = max(0, (sh - h) // 2 - 20)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _apply_windows_taskbar_fix(self) -> None:
        """Re-add the app to the Windows taskbar after overrideredirect."""
        try:
            import ctypes

            GWL_EXSTYLE = -20
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080

            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            style = ctypes.windll.user32.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
            style = (style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, style)

            # Re-apply the frameless state so the change takes effect.
            self.root.withdraw()
            self.root.after(10, self.root.deiconify)
        except Exception:
            pass  # Non-fatal: window still works, just no taskbar entry.

    ###########################################################################
    # Layout
    ###########################################################################

    def _create_layout(self) -> None:
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=BOTH, expand=True)

        # Custom chrome replaces the native menu + title bars.
        self.titlebar = TitleBar(self.main_frame, controller=self)
        self.titlebar.pack(fill="x")

        tk.Frame(self.main_frame, bg=Palette.BORDER, height=1).pack(fill="x")

        self.workspace = ttk.Frame(self.main_frame)
        self.workspace.pack(fill=BOTH, expand=True)

        self.sidebar = Sidebar(self.workspace, self.show_page)
        self.sidebar.pack(side="left", fill="y")

        self.content_frame = ttk.Frame(self.workspace, padding=0)
        self.content_frame.pack(side=LEFT, fill=BOTH, expand=True)

        self.page_manager = PageManager(self.content_frame)

        self.status_bar = StatusBar(self.main_frame, resize_handler=self)
        self.status_bar.pack(side="bottom", fill="x")

        # Document handling: connects the editor page, status bar,
        # settings, and file dialogs.
        self.documents = DocumentManager(
            root=self.root,
            editor_page=self.page_manager.pages["editor"],
            status_bar=self.status_bar,
            settings=self.settings,
        )

        self.show_page("home")

    def show_page(self, page_name: str) -> None:
        self.page_manager.show_page(page_name)
        self.sidebar.set_active(page_name)
        self.status_bar.set_status("Ready")

    def reload_plugins(self) -> None:
        """Re-apply plugin contributions to templates + toolbox."""
        self.plugin_service.apply_to_toolbox()
        self.template_service.dirs = [self.template_service.dirs[0]] + \
            self.plugin_service.template_dirs()
        self.template_service.reload()

    def offer_recovery(self) -> None:
        """On startup, offer to restore autosaved work."""
        from tkinter import messagebox

        if not self.documents.has_recovery():
            return

        if messagebox.askyesno(
            "Recover unsaved work",
            "NFO Studio found unsaved work from a previous session.\n"
            "Recover it now?",
            parent=self.root,
        ):
            if self.documents.recover():
                self.show_page("editor")
        else:
            self.documents.clear_autosave()

    ###########################################################################
    # Window controls (called by TitleBar)
    ###########################################################################

    def close_window(self) -> None:
        if self.documents.can_close():
            self.settings.save()
            self.root.quit()

    def minimize_window(self) -> None:
        # overrideredirect windows cannot iconify directly; temporarily
        # restore the native frame, iconify, then re-frame on restore.
        self.root.overrideredirect(False)
        self.root.iconify()

    def toggle_maximize(self) -> None:
        if self.is_maximized:
            self.is_maximized = False
            if self._normal_geometry:
                self.root.geometry(self._normal_geometry)
        else:
            self._normal_geometry = self.root.geometry()
            self.is_maximized = True
            self.root.geometry(self._work_area_geometry())

    def _work_area_geometry(self) -> str:
        """Full work area (excludes the Windows taskbar when possible)."""
        if sys.platform == "win32":
            try:
                import ctypes

                class RECT(ctypes.Structure):
                    _fields_ = [("left", ctypes.c_long),
                                ("top", ctypes.c_long),
                                ("right", ctypes.c_long),
                                ("bottom", ctypes.c_long)]

                SPI_GETWORKAREA = 0x0030
                rect = RECT()
                ctypes.windll.user32.SystemParametersInfoW(
                    SPI_GETWORKAREA, 0, ctypes.byref(rect), 0
                )
                w = rect.right - rect.left
                h = rect.bottom - rect.top
                return f"{w}x{h}+{rect.left}+{rect.top}"
            except Exception:
                pass

        return (f"{self.root.winfo_screenwidth()}"
                f"x{self.root.winfo_screenheight()}+0+0")

    ###########################################################################
    # Dragging (called by TitleBar)
    ###########################################################################

    def start_move(self, event) -> None:
        self._drag_offset = (event.x_root - self.root.winfo_x(),
                             event.y_root - self.root.winfo_y())

    def on_move(self, event) -> None:
        if self.is_maximized:
            # Dragging a maximized window restores it under the cursor.
            self.toggle_maximize()
            self.titlebar.refresh_maximize_glyph()
            self._drag_offset = (self.root.winfo_width() // 2, 18)

        dx, dy = self._drag_offset
        self.root.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    ###########################################################################
    # Resizing (called by StatusBar grip)
    ###########################################################################

    def start_resize(self, event) -> None:
        self._resize_start = (event.x_root, event.y_root,
                              self.root.winfo_width(),
                              self.root.winfo_height())

    def on_resize(self, event) -> None:
        x0, y0, w0, h0 = self._resize_start
        w = max(MIN_WINDOW_WIDTH, w0 + (event.x_root - x0))
        h = max(MIN_WINDOW_HEIGHT, h0 + (event.y_root - y0))
        self.root.geometry(f"{w}x{h}")

    ###########################################################################
    # Menu actions (called by TitleBar menus)
    ###########################################################################

    def menu_action(self, action: str) -> None:
        docs = self.documents

        handlers = {
            "new": self._action_new,
            "open": self._action_open,
            "save": docs.save_file,
            "save_as": docs.save_file_as,
            "export": docs.export_current,
            "open_project": self.open_project,
            "exit": self.close_window,
            "undo": docs.undo,
            "redo": docs.redo,
            "cut": docs.cut,
            "copy": docs.copy,
            "paste": docs.paste,
            "copy_all": docs.copy_all,
        }

        pages = {
            "template_manager": "templates",
            "settings": "settings",
        }

        handler = handlers.get(action)

        if handler is not None:
            handler()
            return

        if action in pages:
            self.show_page(pages[action])
            return

        if action == "refresh":
            self.template_service.reload()
            page = self.page_manager.current_page
            if page is not None and hasattr(page, "on_show"):
                page.on_show()
            self.status_bar.set_status("Refreshed")
            return

        # Remaining actions land in later phases.
        self.status_bar.set_status(f"'{action}' is coming in a later phase")

    def _action_new(self) -> None:
        if self.documents.new_file():
            self.show_page("editor")

    def _action_open(self) -> None:
        if self.documents.open_file():
            self.show_page("editor")

    ###########################################################################
    # Recent files (called by TitleBar + HomePage)
    ###########################################################################

    def open_project(self) -> None:
        """Open a .nfoproj via dialog and show the Builder."""
        builder = self.page_manager.pages["builder"]
        self.show_page("builder")
        builder.open_project_dialog()

    def open_project_path(self, path: str) -> None:
        """Open a specific .nfoproj (recent lists use this)."""
        builder = self.page_manager.pages["builder"]
        if builder.open_project_path(path):
            self.show_page("builder")

    def get_recent_projects(self) -> list[str]:
        svc = getattr(self, "project_service", None)
        return svc.recent_projects() if svc else []

    def get_recent_files(self) -> list[str]:
        # Pages may ask during startup, before the DocumentManager exists.
        docs = getattr(self, "documents", None)
        return docs.recent_files() if docs else []

    def open_recent(self, path: str) -> None:
        if self.documents.open_path(path):
            self.show_page("editor")

    ###########################################################################
    # Events
    ###########################################################################

    def _bind_events(self) -> None:
        # Re-apply the frameless style when restored from the taskbar.
        self.root.bind("<Map>", self._on_map)

        # Global keyboard shortcuts. Cut/copy/paste and undo/redo are
        # native to the Text widget, so only file actions and Copy All
        # need explicit bindings.
        self.root.bind("<Control-n>", lambda e: self.menu_action("new"))
        self.root.bind("<Control-o>", lambda e: self.menu_action("open"))
        self.root.bind("<Control-s>", lambda e: self.menu_action("save"))
        self.root.bind("<Control-S>", lambda e: self.menu_action("save_as"))
        self.root.bind("<Control-C>", lambda e: self.menu_action("copy_all"))
        self.root.bind("<Control-e>", lambda e: self.menu_action("export"))

        # The Text widget has legacy Emacs-style class bindings
        # (Ctrl+O inserts a line, Ctrl+N moves the cursor, Ctrl+Y can
        # paste). Bind on the widget itself and return "break" so our
        # shortcuts win while typing in the editor.
        text = self.documents.text
        for seq, action in (
            ("<Control-n>", "new"),
            ("<Control-o>", "open"),
            ("<Control-s>", "save"),
            ("<Control-S>", "save_as"),
            ("<Control-y>", "redo"),
            ("<Control-C>", "copy_all"),
        ):
            text.bind(
                seq,
                lambda e, a=action: (self.menu_action(a), "break")[1],
            )

    def _on_map(self, _event) -> None:
        if not self.root.overrideredirect():
            self.root.overrideredirect(True)
            if sys.platform == "win32":
                self.root.after(10, self._apply_windows_taskbar_fix)
