"""
export_service.py

Export an NFO's text to every supported format.

Formats
-------
  .nfo   CP437 bytes (authentic; delegates to FileService)
  .txt   UTF-8 text
  .png   rendered image (Pillow) in a preview theme, optional scanlines
  .pdf   paginated document (reportlab) in a preview theme
  .diz   FILE_ID.DIZ companion, auto-condensed to <=10 lines x 45 cols
  .ans   ANSI text with SGR color codes (stretch)

Every text-producing path stays CP437-safe where the format is meant
to be (.nfo, .diz, .ans); .txt and image formats accept anything.

Theme palettes mirror the on-screen PreviewPane so exports look like
what the user sees.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

from src.models.document import NFODocument
from src.services.file_service import FileService

###############################################################################
# Theme palettes (hex) — mirror widgets/preview_pane THEMES
###############################################################################

EXPORT_THEMES: dict[str, dict[str, str]] = {
    "DARK":  {"bg": "#12161f", "fg": "#55ff88", "scan": "#000000"},
    "BLUE":  {"bg": "#0000a8", "fg": "#fcfcfc", "scan": "#000040"},
    "GREEN": {"bg": "#031003", "fg": "#33ff33", "scan": "#000a00"},
    "AMBER": {"bg": "#100900", "fg": "#ffb000", "scan": "#0a0500"},
}

# ANSI 8-color SGR foregrounds for .ans export, per theme
ANSI_FG = {"DARK": 32, "BLUE": 37, "GREEN": 32, "AMBER": 33}
ANSI_BG = {"DARK": 40, "BLUE": 44, "GREEN": 40, "AMBER": 40}


class ExportError(Exception):
    """Raised when an export fails."""


class ExportService:
    """Renders NFO text to files in various formats."""

    def __init__(self) -> None:
        self.file_service = FileService()

    ###########################################################################
    # Text formats
    ###########################################################################

    def export_nfo(self, text: str, path: str | Path,
                   line_ending: str = "\r\n") -> None:
        """Authentic CP437 .nfo (byte round-trip via FileService)."""
        from src.services.file_service import FileServiceError

        doc = NFODocument(encoding="cp437", line_ending=line_ending)
        doc.content = self._normalize(text)
        try:
            self.file_service.save(doc, path)
        except FileServiceError as exc:
            raise ExportError(str(exc)) from exc

    def export_txt(self, text: str, path: str | Path,
                   line_ending: str = "\r\n") -> None:
        """UTF-8 .txt."""
        out = self._normalize(text).replace("\n", line_ending)
        try:
            Path(path).write_text(out, encoding="utf-8")
        except OSError as exc:
            raise ExportError(f"Could not write {path}: {exc}") from exc

    @staticmethod
    def _normalize(text: str) -> str:
        """Collapse any CRLF/CR to LF so the target ending applies once."""
        return text.replace("\r\n", "\n").replace("\r", "\n")

    ###########################################################################
    # FILE_ID.DIZ
    ###########################################################################

    def make_diz(self, text: str, max_lines: int = 10,
                 max_cols: int = 45) -> str:
        """
        Condense an NFO into a FILE_ID.DIZ.

        The DIZ standard is <=10 lines of <=45 columns. We keep the most
        "informative" lines: any banner-looking art at the very top,
        then lines that carry release data (contain ':' or keywords),
        trimmed and width-clipped.
        """
        raw_lines = [ln.rstrip() for ln in text.split("\n")]

        KEYWORDS = ("release", "cracked", "supplier", "date", "group",
                    "size", "version", "presents", "os", "genre", "format")

        picked: list[str] = []

        # 1) leading non-empty art lines (up to 3) for a bit of flavor
        art = []
        for ln in raw_lines:
            if not ln.strip():
                if art:
                    break
                continue
            art.append(ln)
            if len(art) >= 3:
                break

        # 2) informative data lines
        data = []
        for ln in raw_lines:
            low = ln.lower()
            if ":" in ln or any(k in low for k in KEYWORDS):
                cleaned = ln.strip()
                if cleaned and cleaned not in data:
                    data.append(cleaned)

        # assemble: some art + data, clipped to the DIZ box
        for ln in art + data:
            clipped = ln[:max_cols].rstrip()
            if clipped:
                picked.append(clipped)
            if len(picked) >= max_lines:
                break

        # fallback: first non-empty lines
        if not picked:
            for ln in raw_lines:
                if ln.strip():
                    picked.append(ln.strip()[:max_cols])
                if len(picked) >= max_lines:
                    break

        from src.services.ascii_toolbox import scrub_cp437
        return "\n".join(scrub_cp437(ln) for ln in picked[:max_lines])

    def export_diz(self, text: str, path: str | Path) -> None:
        diz = self.make_diz(text)
        self.export_nfo(diz, path)

    ###########################################################################
    # PNG (Pillow)
    ###########################################################################

    def export_png(self, text: str, path: str | Path,
                   theme: str = "DARK", scanlines: bool = False,
                   font_size: int = 16, padding: int = 24) -> None:
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError as exc:
            raise ExportError("Pillow is not installed.") from exc

        colors = EXPORT_THEMES.get(theme, EXPORT_THEMES["DARK"])
        font = self._load_pil_font(font_size)

        lines = text.split("\n")

        # measure with a reference glyph (monospace)
        bbox = font.getbbox("M")
        char_w = bbox[2] - bbox[0]
        line_h = int((bbox[3] - bbox[1]) * 1.55) or font_size + 4

        max_cols = max((len(ln) for ln in lines), default=1)
        width = padding * 2 + max_cols * char_w
        height = padding * 2 + len(lines) * line_h

        img = Image.new("RGB", (max(width, 64), max(height, 64)),
                        colors["bg"])
        draw = ImageDraw.Draw(img)

        for i, line in enumerate(lines):
            if line:
                draw.text((padding, padding + i * line_h), line,
                          font=font, fill=colors["fg"])

        if scanlines:
            scan = Image.new("RGBA", img.size, (0, 0, 0, 0))
            sdraw = ImageDraw.Draw(scan)
            r, g, b = Image.new("RGB", (1, 1), colors["scan"]).getpixel((0, 0))
            for y in range(0, img.height, 3):
                sdraw.line([(0, y), (img.width, y)], fill=(r, g, b, 90))
            img = Image.alpha_composite(img.convert("RGBA"), scan).convert("RGB")

        try:
            img.save(str(path))
        except OSError as exc:
            raise ExportError(f"Could not write {path}: {exc}") from exc

    def _load_pil_font(self, size: int):
        from PIL import ImageFont

        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeMono.ttf",
            "C:/Windows/Fonts/consola.ttf",
            "C:/Windows/Fonts/cour.ttf",
            "/System/Library/Fonts/Menlo.ttc",
        ]
        for path in candidates:
            if Path(path).exists():
                try:
                    return ImageFont.truetype(path, size)
                except OSError:
                    continue
        return ImageFont.load_default()

    ###########################################################################
    # PDF (reportlab)
    ###########################################################################

    def export_pdf(self, text: str, path: str | Path,
                   theme: str = "DARK", font_size: int = 10) -> None:
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.units import inch
            from reportlab.pdfgen import canvas as pdfcanvas
        except ImportError as exc:
            raise ExportError("reportlab is not installed.") from exc

        colors = EXPORT_THEMES.get(theme, EXPORT_THEMES["DARK"])
        bg = self._hex_to_unit(colors["bg"])
        fg = self._hex_to_unit(colors["fg"])

        page_w, page_h = letter
        margin = 0.5 * inch
        leading = font_size * 1.25

        try:
            c = pdfcanvas.Canvas(str(path), pagesize=letter)
        except OSError as exc:
            raise ExportError(f"Could not write {path}: {exc}") from exc

        lines = text.split("\n")
        usable_h = page_h - 2 * margin
        lines_per_page = max(1, int(usable_h // leading))

        def start_page():
            c.setFillColorRGB(*bg)
            c.rect(0, 0, page_w, page_h, fill=1, stroke=0)
            c.setFillColorRGB(*fg)
            c.setFont("Courier", font_size)

        start_page()
        y = page_h - margin
        count = 0

        for line in lines:
            if count and count % lines_per_page == 0:
                c.showPage()
                start_page()
                y = page_h - margin
            # reportlab drops chars outside Courier's set; keep it readable
            c.drawString(margin, y, line)
            y -= leading
            count += 1

        c.showPage()
        c.save()

    @staticmethod
    def _hex_to_unit(hex_color: str) -> tuple[float, float, float]:
        h = hex_color.lstrip("#")
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

    ###########################################################################
    # ANSI (.ans) — stretch
    ###########################################################################

    def export_ans(self, text: str, path: str | Path,
                   theme: str = "DARK") -> None:
        """
        Export as an ANSI text file.

        Wraps CP437-scrubbed content in SGR color codes for the theme,
        so it displays in colour in ANSI-aware viewers / terminals.
        """
        from src.services.ascii_toolbox import scrub_cp437

        fg = ANSI_FG.get(theme, 37)
        bg = ANSI_BG.get(theme, 40)

        body = scrub_cp437(text).replace("\n", "\r\n")
        payload = f"\x1b[{bg};{fg}m{body}\x1b[0m\r\n"

        try:
            # ANSI art is CP437-encoded by convention
            Path(path).write_bytes(payload.encode("cp437", errors="replace"))
        except OSError as exc:
            raise ExportError(f"Could not write {path}: {exc}") from exc


###############################################################################
# Format registry (drives the export dialog)
###############################################################################

# id -> (label, extension, needs_theme, supports_scanlines, cp437_note)
EXPORT_FORMATS = [
    ("nfo", "NFO file (CP437)", ".nfo", False, False, True),
    ("txt", "Text file (UTF-8)", ".txt", False, False, False),
    ("png", "PNG image", ".png", True, True, False),
    ("pdf", "PDF document", ".pdf", True, False, False),
    ("diz", "FILE_ID.DIZ", ".diz", False, False, True),
    ("ans", "ANSI art (.ans)", ".ans", True, False, True),
]
