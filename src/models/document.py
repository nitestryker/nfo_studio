"""
document.py

The NFODocument model.

Represents one open NFO document: its text, where it lives on disk,
how it's encoded, its original line endings, and whether it has
unsaved changes.

The in-memory text ALWAYS uses "\n" line endings (what tk's Text
widget works with). The original encoding and line-ending style are
remembered so saving reproduces the file byte-for-byte.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


# Encodings NFO Studio works with.
ENCODING_CP437 = "cp437"    # authentic scene NFO encoding
ENCODING_UTF8 = "utf-8"
ENCODING_UTF8_BOM = "utf-8-sig"

# Line-ending styles.
LE_CRLF = "\r\n"            # classic DOS / Windows (most real NFOs)
LE_LF = "\n"                # Unix


@dataclass
class NFODocument:
    """One open document."""

    content: str = ""
    path: Path | None = None
    encoding: str = ENCODING_CP437
    line_ending: str = LE_CRLF
    dirty: bool = False

    # Content exactly as last loaded/saved, for change detection.
    _saved_content: str = field(default="", repr=False)

    ###########################################################################
    # Identity
    ###########################################################################

    @property
    def display_name(self) -> str:
        """Filename to show in the UI."""
        return self.path.name if self.path else "untitled.nfo"

    @property
    def is_untitled(self) -> bool:
        return self.path is None

    ###########################################################################
    # Change tracking
    ###########################################################################

    def mark_saved(self, content: str) -> None:
        """Record content as the on-disk state."""
        self.content = content
        self._saved_content = content
        self.dirty = False

    def update_content(self, content: str) -> None:
        """Update content from the editor and recompute dirty state."""
        self.content = content
        self.dirty = content != self._saved_content

    ###########################################################################
    # Metrics
    ###########################################################################

    def canvas_size(self) -> tuple[int, int]:
        """(columns, rows) of the current content."""
        lines = self.content.split("\n")
        cols = max((len(line) for line in lines), default=0)
        return cols, len(lines)
