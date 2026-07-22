"""
page_manager.py

Manages switching between application pages.
"""

from __future__ import annotations

import tkinter as tk

import ttkbootstrap as ttk

from src.app import theme
from src.app.theme import Palette
from src.pages.base_page import BasePage
from src.pages.home_page import HomePage
from src.pages.editor_page import EditorPage
from src.pages.composer_page import ComposerPage
from src.pages.builder_page import BuilderPage
from src.pages.templates_page import TemplatesPage
from src.pages.banner_page import BannerPage
from src.pages.charmap_page import CharMapPage
from src.pages.border_page import BorderPage
from src.pages.ascii_art_page import AsciiArtPage
from src.pages.plugins_page import PluginsPage
from src.pages.settings_page import SettingsPage
from src.pages.fun_page import FunPage


class PlaceholderPage(BasePage):
    """Shown for pages that are not built yet."""

    PAGE_TITLE = "Coming Soon"

    def __init__(self, parent, title: str):
        self._title = title
        super().__init__(parent)

    def build(self) -> None:
        outer = tk.Frame(self, bg=Palette.BG)
        outer.pack(fill="both", expand=True)

        center = tk.Frame(outer, bg=Palette.BG)
        center.place(relx=0.5, rely=0.45, anchor="center")

        tk.Label(
            center, text="░▒▓", bg=Palette.BG, fg=Palette.FG_DIM,
            font=theme.mono(22, "bold"),
        ).pack()

        tk.Label(
            center, text=self._title.upper(), bg=Palette.BG, fg=Palette.FG,
            font=theme.mono(14, "bold"), pady=8,
        ).pack()

        tk.Label(
            center, text="This module is coming in a future build.",
            bg=Palette.BG, fg=Palette.FG_MUTED, font=theme.ui(10),
        ).pack()


class PageManager:
    """Creates and manages application pages."""

    PLACEHOLDER_TITLES = {
        "open": "Open Project",
    }

    def __init__(self, parent: ttk.Frame) -> None:
        self.parent = parent
        self.pages: dict[str, BasePage] = {}
        self.current_page: BasePage | None = None

        self._register_pages()

    def _register_pages(self) -> None:
        """Register all application pages."""

        self.pages = {
            "home": HomePage(self.parent),
            "editor": EditorPage(self.parent),
            "composer": ComposerPage(self.parent),
            "builder": BuilderPage(self.parent),
            "templates": TemplatesPage(self.parent),
            "banner": BannerPage(self.parent),
            "cp437": CharMapPage(self.parent),
            "border": BorderPage(self.parent),
            "ascii": AsciiArtPage(self.parent),
            "plugins": PluginsPage(self.parent),
            "settings": SettingsPage(self.parent),
            "fun": FunPage(self.parent),
        }

        for name, title in self.PLACEHOLDER_TITLES.items():
            self.pages[name] = PlaceholderPage(self.parent, title)

        # Hide everything initially
        for page in self.pages.values():
            page.pack_forget()

    def show_page(self, name: str) -> None:
        """Display a page by name."""

        if self.current_page:
            self.current_page.pack_forget()

        page = self.pages.get(name, self.pages["home"])
        page.pack(fill="both", expand=True)
        self.current_page = page

        if hasattr(page, "on_show"):
            page.on_show()
