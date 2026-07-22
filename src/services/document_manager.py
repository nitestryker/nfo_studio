"""
document_manager.py

Coordinates the current document with the UI.

Owns the active NFODocument and connects it to:
  - the editor widget (content in/out, undo stack)
  - the status bar (filename, dirty dot, Ln/Col, canvas size, encoding)
  - file dialogs (open / save as / unsaved-changes prompts)
  - the recent-files list (persisted via Settings)

MainWindow delegates all File/Edit menu actions here.
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from src.models.document import NFODocument
from src.app.constants import CONFIG_DIR
from src.services.file_service import FileService, FileServiceError

FILE_TYPES = [
    ("NFO files", "*.nfo"),
    ("DIZ files", "*.diz"),
    ("Text files", "*.txt"),
    ("All files", "*.*"),
]

MAX_RECENT = 10


class DocumentManager:
    """Manages the active document and its connection to the UI."""

    def __init__(self, root, editor_page, status_bar, settings,
                 on_document_changed=None) -> None:
        self.root = root
        self.editor_page = editor_page
        self.editor = editor_page.editor          # NFOEditor widget
        self.text = self.editor.text              # underlying tk.Text
        self.status_bar = status_bar
        self.settings = settings
        self.on_document_changed = on_document_changed

        self.file_service = FileService()
        self.document = NFODocument()

        self._bind_editor_events()
        self._sync_status(full=True)

        self._autosave_job = None
        self._autosave_path = CONFIG_DIR / "autosave.nfo"
        self._autosave_meta = CONFIG_DIR / "autosave.json"
        self._schedule_autosave()

    ###########################################################################
    # Autosave / crash recovery
    ###########################################################################

    def _autosave_interval_ms(self) -> int:
        seconds = int(self.settings.get("autosave_seconds", 30))
        return max(5, seconds) * 1000

    def _schedule_autosave(self) -> None:
        if self._autosave_job is not None:
            self.root.after_cancel(self._autosave_job)
        if self.settings.get("autosave_enabled", True):
            self._autosave_job = self.root.after(
                self._autosave_interval_ms(), self._autosave_tick)

    def _autosave_tick(self) -> None:
        self._autosave_job = None
        try:
            self._pull_from_editor()
            if self.document.dirty and self.document.content.strip():
                import json
                CONFIG_DIR.mkdir(parents=True, exist_ok=True)
                self._autosave_path.write_text(
                    self.document.content, encoding="utf-8")
                self._autosave_meta.write_text(json.dumps({
                    "path": str(self.document.path)
                            if self.document.path else None,
                    "display_name": self.document.display_name,
                }), encoding="utf-8")
        except Exception:                             # noqa: BLE001
            pass
        finally:
            self._schedule_autosave()

    def clear_autosave(self) -> None:
        for p in (self._autosave_path, self._autosave_meta):
            try:
                p.unlink()
            except OSError:
                pass

    def has_recovery(self) -> bool:
        return self._autosave_path.exists() and self._autosave_meta.exists()

    def recover(self) -> bool:
        """Load the autosaved content as an untitled recovered doc."""
        try:
            content = self._autosave_path.read_text(encoding="utf-8")
        except OSError:
            return False

        self.document = NFODocument()
        self._load_into_editor(content)
        self.document.update_content(content)
        self._sync_status(full=True)
        self.status_bar.set_status("Recovered unsaved work from last session")
        self.clear_autosave()
        return True

    def apply_autosave_settings(self) -> None:
        """Re-arm autosave after settings change."""
        self._schedule_autosave()

    ###########################################################################
    # File actions
    ###########################################################################

    def new_file(self) -> bool:
        """Start a fresh untitled document."""
        if not self._confirm_discard():
            return False

        self.document = NFODocument()
        self._load_into_editor("")
        self._sync_status(full=True)
        self.status_bar.set_status("New document")
        return True

    def open_file(self) -> bool:
        """Open via file dialog."""
        if not self._confirm_discard():
            return False

        path = filedialog.askopenfilename(
            parent=self.root,
            title="Open NFO",
            filetypes=FILE_TYPES,
        )
        if not path:
            return False

        return self.open_path(path, confirm=False)

    def open_path(self, path: str | Path, confirm: bool = True) -> bool:
        """Open a specific file (used by recent-files lists)."""
        if confirm and not self._confirm_discard():
            return False

        try:
            self.document = self.file_service.open(path)
        except FileServiceError as exc:
            messagebox.showerror("Open failed", str(exc), parent=self.root)
            return False

        self._load_into_editor(self.document.content)
        self._add_recent(self.document.path)
        self._sync_status(full=True)
        self.status_bar.set_status(
            f"Opened {self.document.display_name} "
            f"({self.document.encoding.upper()})"
        )
        return True

    def save_file(self) -> bool:
        """Save; falls through to Save As for untitled documents."""
        if self.document.is_untitled:
            return self.save_file_as()
        return self._write(None)

    def save_file_as(self) -> bool:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save NFO As",
            defaultextension=".nfo",
            initialfile=self.document.display_name,
            filetypes=FILE_TYPES,
        )
        if not path:
            return False
        return self._write(path)

    def _write(self, path: str | None) -> bool:
        self._pull_from_editor()
        try:
            self.file_service.save(self.document, path)
        except FileServiceError as exc:
            messagebox.showerror("Save failed", str(exc), parent=self.root)
            return False

        self.text.edit_modified(False)
        self._add_recent(self.document.path)
        self._sync_status(full=True)
        self.clear_autosave()
        self.status_bar.set_status(f"Saved {self.document.display_name}")
        return True

    def load_generated(self, content: str) -> bool:
        """Load generated text (Composer/Builder) as a new untitled
        document, ready to be saved as .nfo."""
        if not self._confirm_discard():
            return False

        self.document = NFODocument()          # cp437 + CRLF defaults
        self._load_into_editor(content)
        self.document.update_content(content)  # untitled + content = dirty
        self._sync_status(full=True)
        return True

    ###########################################################################
    # Edit actions
    ###########################################################################

    def undo(self) -> None:
        try:
            self.text.edit_undo()
        except tk.TclError:
            pass

    def redo(self) -> None:
        try:
            self.text.edit_redo()
        except tk.TclError:
            pass

    def cut(self) -> None:
        self.text.event_generate("<<Cut>>")

    def copy(self) -> None:
        self.text.event_generate("<<Copy>>")

    def paste(self) -> None:
        self.text.event_generate("<<Paste>>")

    def insert_at_cursor(self, snippet: str) -> None:
        """Insert a snippet at the editor cursor (tool pages use this)."""
        self.text.insert("insert", snippet)
        self.editor.focus_editor()
        self.text.see("insert")

    def export_current(self) -> None:
        """Open the export dialog for the current document text."""
        from src.gui.export_dialog import ExportDialog

        self._pull_from_editor()
        dialog = ExportDialog(
            self.root, self.document.content,
            self.document.display_name, self.settings,
        )
        self.root.wait_window(dialog)
        result = getattr(dialog, "_result", None)
        if result:
            self.status_bar.set_status(result)

    def copy_all(self) -> None:
        """Copy the entire document to the clipboard."""
        self._pull_from_editor()
        self.root.clipboard_clear()
        self.root.clipboard_append(self.document.content)
        self.status_bar.set_status("Copied entire document to clipboard")

    ###########################################################################
    # Exit / discard protection
    ###########################################################################

    def can_close(self) -> bool:
        """Called before closing the app."""
        return self._confirm_discard()

    def _confirm_discard(self) -> bool:
        """True if it's safe to discard the current document."""
        self._pull_from_editor()

        if not self.document.dirty:
            return True

        answer = messagebox.askyesnocancel(
            "Unsaved changes",
            f"Save changes to {self.document.display_name}?",
            parent=self.root,
        )

        if answer is None:            # Cancel
            return False
        if answer:                    # Yes -> save first
            return self.save_file()
        return True                   # No -> discard

    ###########################################################################
    # Recent files
    ###########################################################################

    def recent_files(self) -> list[str]:
        """Existing recent files, most recent first."""
        recents = self.settings.get("recent_files", [])
        return [p for p in recents if Path(p).exists()]

    def _add_recent(self, path: Path | None) -> None:
        if path is None:
            return

        entry = str(path.resolve())
        recents = [p for p in self.settings.get("recent_files", [])
                   if p != entry]
        recents.insert(0, entry)

        self.settings.set("recent_files", recents[:MAX_RECENT])
        self.settings.save()

    ###########################################################################
    # Editor <-> document sync
    ###########################################################################

    def _load_into_editor(self, content: str) -> None:
        self.editor.set_text(content)
        self.text.edit_reset()            # clear undo history
        self.text.edit_modified(False)
        self.text.mark_set("insert", "1.0")
        self.editor.focus_editor()

        # The <<Modified>> event can be missed during load because we
        # reset the flag immediately; sync the preview explicitly.
        self.editor_page.refresh_preview()

    def _pull_from_editor(self) -> None:
        self.document.update_content(self.editor.get_text())

    def _bind_editor_events(self) -> None:
        # add="+" keeps the editor page's own preview binding intact.
        self.text.bind("<<Modified>>", self._on_modified, add="+")
        self.text.bind("<KeyRelease>", self._on_cursor_moved, add="+")
        self.text.bind("<ButtonRelease-1>", self._on_cursor_moved, add="+")

    def _on_modified(self, _event) -> None:
        # <<Modified>> fires once per flag change; the editor page's
        # handler resets the flag, so both handlers see each edit.
        self._pull_from_editor()
        self._sync_status(full=True)
        if callable(self.on_document_changed):
            self.on_document_changed()

    def _on_cursor_moved(self, _event=None) -> None:
        line, col = self.text.index("insert").split(".")
        self.status_bar.set_cursor(int(line), int(col) + 1)

    ###########################################################################
    # Status bar
    ###########################################################################

    def _sync_status(self, full: bool = False) -> None:
        doc = self.document

        self.status_bar.set_file_info(doc.display_name, doc.dirty)

        if full:
            cols, rows = doc.canvas_size()
            self.status_bar.set_canvas(cols, rows)
            self.status_bar.set_encoding(doc.encoding)
            self._on_cursor_moved()
