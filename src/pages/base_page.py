"""
base_page.py

Base class for all application pages.
"""

from __future__ import annotations

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH


class BasePage(ttk.Frame):
    """
    Base class for every page in NFO Studio.

    All future pages inherit from this class.
    """

    PAGE_TITLE = "Untitled"

    def __init__(self, parent):

        super().__init__(parent)

        self.pack(fill=BOTH, expand=True)

        self.build()

    def build(self):
        """
        Build the page.

        Child classes override this.
        """

        raise NotImplementedError(
            "Pages must implement build()."
        )