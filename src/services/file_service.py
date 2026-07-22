"""
file_service.py

Reading and writing NFO files with correct encoding handling.

Why this matters
----------------
Authentic .NFO files are encoded in CP437 (the original IBM PC / DOS
code page) — that's where all the box-drawing (║ ╔ ═) and shade
(░ ▒ ▓) characters live as single bytes. Modern text editors often
mangle these files by assuming UTF-8.

Strategy
--------
READ:  files are read as raw bytes, then decoded:
         1. UTF-8 BOM present            -> utf-8-sig
         2. Strict UTF-8 decode succeeds
            AND uses multi-byte chars    -> utf-8
         3. Otherwise                    -> cp437
       (CP437 can decode *any* byte sequence, so it is the fallback.
        Pure-ASCII files decode identically either way.)

       Line endings are detected (CRLF vs LF) and normalized to "\n"
       in memory; the original style is remembered.

WRITE: text is re-encoded with the document's encoding and its
       original line endings are restored — so an untouched file
       saves back byte-for-byte identical.
"""

from __future__ import annotations

from pathlib import Path

from src.models.document import (
    ENCODING_CP437,
    ENCODING_UTF8,
    ENCODING_UTF8_BOM,
    LE_CRLF,
    LE_LF,
    NFODocument,
)


class FileServiceError(Exception):
    """Raised when a file cannot be read or written."""


class FileService:
    """Encoding-aware file I/O for NFO documents."""

    ###########################################################################
    # Reading
    ###########################################################################

    def open(self, path: str | Path) -> NFODocument:
        """Read a file into a new NFODocument."""
        path = Path(path)

        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise FileServiceError(f"Could not read {path.name}: {exc}") from exc

        encoding = self._detect_encoding(raw)

        text = raw.decode(encoding)

        line_ending = self._detect_line_ending(text)
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        doc = NFODocument(
            path=path,
            encoding=encoding,
            line_ending=line_ending,
        )
        doc.mark_saved(text)
        return doc

    @staticmethod
    def _detect_encoding(raw: bytes) -> str:
        if raw.startswith(b"\xef\xbb\xbf"):
            return ENCODING_UTF8_BOM

        try:
            decoded = raw.decode("utf-8")
        except UnicodeDecodeError:
            return ENCODING_CP437

        # Valid UTF-8. If it actually uses multi-byte sequences it was
        # authored as UTF-8; pure ASCII is treated as CP437 (identical
        # bytes either way, and CP437 is the scene default).
        if len(decoded) != len(raw):
            return ENCODING_UTF8

        return ENCODING_CP437

    @staticmethod
    def _detect_line_ending(text: str) -> str:
        crlf = text.count("\r\n")
        lf = text.count("\n") - crlf
        return LE_CRLF if crlf >= lf and crlf > 0 else (
            LE_LF if lf > 0 else LE_CRLF
        )

    ###########################################################################
    # Writing
    ###########################################################################

    def save(self, doc: NFODocument, path: str | Path | None = None) -> None:
        """
        Save a document.

        Saves to `path` if given (Save As), otherwise the document's
        own path. Updates the document's path and saved state.
        """
        target = Path(path) if path is not None else doc.path

        if target is None:
            raise FileServiceError("No file path set (use Save As).")

        text = doc.content

        # Restore the document's native line endings.
        out = text.replace("\n", doc.line_ending)

        try:
            data = out.encode(doc.encoding)
        except UnicodeEncodeError as exc:
            # Character not representable in CP437: refuse rather than
            # silently corrupt the file.
            bad = out[exc.start:exc.end]
            raise FileServiceError(
                f"Character {bad!r} cannot be saved as CP437.\n"
                f"Remove it or save the file as UTF-8."
            ) from exc

        try:
            target.write_bytes(data)
        except OSError as exc:
            raise FileServiceError(
                f"Could not write {target.name}: {exc}") from exc

        doc.path = target
        doc.mark_saved(text)
