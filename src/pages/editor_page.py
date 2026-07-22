"""
editor_page.py

Main editor page for NFO Studio.
"""

from __future__ import annotations

import ttkbootstrap as ttk

from src.pages.base_page import BasePage
from src.widgets.nfo_editor import NFOEditor
from src.widgets.preview_pane import PreviewPane


class EditorPage(BasePage):
    """
    Main NFO editing page.
    """

    PAGE_TITLE = "Editor"

    def build(self) -> None:
        """
        Build the editor layout.
        """

        from src.app import theme
        from src.app.theme import Palette

        header = ttk.Frame(self)
        header.pack(fill="x", padx=16, pady=(14, 10))

        ttk.Label(
            header,
            text="NFO EDITOR",
            font=theme.mono(11, "bold"),
            foreground=Palette.CYAN,
        ).pack(side="left")

        self.paned = ttk.Panedwindow(
            self,
            orient="horizontal",
        )

        self.paned.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=(0, 12),
        )

        #
        # Left side - Editor
        #

        editor_frame = ttk.Frame(self.paned)

        self.editor = NFOEditor(editor_frame)
        self.editor.pack(fill="both", expand=True, padx=(0, 4))

        self.paned.add(
            editor_frame,
            weight=3,
        )

        #
        # Right side - Preview
        #

        preview_frame = ttk.Frame(self.paned)

        self.preview = PreviewPane(preview_frame)
        self.preview.pack(fill="both", expand=True, padx=(4, 0))

        self.paned.add(
            preview_frame,
            weight=2,
        )

        #
        # Live preview
        #

        self.editor.text.bind(
            "<<Modified>>",
            self._text_modified,
        )

    def refresh_preview(self) -> None:
        """Force the preview to match the editor (used after loading
        a file, when the modified-flag event can be missed)."""

        self.preview.update_preview(self.editor.get_text())

    def _text_modified(self, event) -> None:
        """
        Keep the preview synchronized.
        """

        widget = self.editor.text

        if widget.edit_modified():

            self.preview.update_preview(
                self.editor.get_text()
            )

            widget.edit_modified(False)