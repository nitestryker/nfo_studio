"""
template_service.py

Template discovery, loading, and rendering.

Discovery : scans templates/*.json (Phase 7 adds plugins/ folders)
Rendering : fills a template's sections with form data

Rendering rules
---------------
- {field:<58} style placeholders use normal Python format specs for
  padding, BUT values are also TRUNCATED to the spec width so an
  over-long value can never break the box border.
- Missing/empty fields render as "" (the padding keeps alignment).
- Wrapped sections word-wrap their field to "wrap" columns and emit
  one "line" template per wrapped line; they are skipped entirely
  when the field is empty or the user disabled the section.
- The special default "@today" becomes the current date.
"""

from __future__ import annotations

import json
import re
import string
import textwrap
from datetime import date
from pathlib import Path

from src.app.constants import TEMPLATE_DIR
from src.models.template import Template


class TemplateError(Exception):
    """Raised when a template cannot be loaded or rendered."""


###############################################################################
# Truncating formatter
###############################################################################

class _TruncatingFormatter(string.Formatter):
    """
    Like str.format, but:
      - unknown fields become ""
      - values are truncated to the format-spec width, so
        "{name:<20}" is ALWAYS exactly 20 chars in the output
    """

    _WIDTH_RE = re.compile(r"[<>^]?(\d+)")

    def get_value(self, key, args, kwargs):
        if isinstance(key, str):
            return kwargs.get(key, "")
        return super().get_value(key, args, kwargs)

    def format_field(self, value, spec):
        out = format(value, spec)

        match = self._WIDTH_RE.fullmatch(spec)
        if match:
            width = int(match.group(1))
            if len(out) > width:
                out = out[:width]

        return out


_formatter = _TruncatingFormatter()


def fill(line: str, data: dict[str, str]) -> str:
    """Fill one template line with data (truncating, missing -> '')."""
    return _formatter.vformat(line, (), data)


###############################################################################
# Sample data (gallery previews)
###############################################################################

SAMPLE_DATA: dict[str, str] = {
    "release_name": "Stellar Assault",
    "version": "v2.16",
    "group": "MYTH",
    "date": "07/22/2026",
    "author": "JST",
    "supplier": "THE PHANTOM",
    "cracker": "JST",
    "website": "https://example.com",
    "email": "myth@example.com",
    "os": "WINDOWS",
    "size": "36 x 1.44MB",
    "format": "MP3 / 320kbps",
    "genre": "DEMOSTYLE",
    "description": "The long awaited sequel is finally here. Fully "
                   "cracked and ready to install. All protection removed.",
    "notes": "Unpack, install, and run. Crack is applied "
             "automatically by the installer.",
    "install": "1. Unzip  2. Install  3. Play",
    "greets": "FLT - RZR - ACD - SKR - DOD - TRSI - PDX",
    "credits": "Code: JST / Art: eS / Music: nB",
    "contact": "We are NOT accepting email. Find us on the boards.",
    "members": "JST - eS - nB - HAWK - VECTOR",
    "recruitment": "Talented crackers and ASCII artists: find us.",
    "tracks": "01. Opening Theme 03:42\n02. Combat Zone 04:18\n"
              "03. Ending Credits 02:55",
}


###############################################################################
# Service
###############################################################################

class TemplateService:
    """Loads templates and renders them with form data."""

    def __init__(self, extra_dirs: list[Path] | None = None) -> None:
        self.dirs: list[Path] = [TEMPLATE_DIR]
        if extra_dirs:
            self.dirs.extend(extra_dirs)

        self.templates: dict[str, Template] = {}
        self.errors: dict[str, str] = {}     # filename -> problem

        self.reload()

    ###########################################################################
    # Discovery
    ###########################################################################

    def reload(self) -> None:
        """Re-scan template directories."""
        self.templates.clear()
        self.errors.clear()

        for folder in self.dirs:
            if not folder.exists():
                continue

            for path in sorted(folder.glob("*.json")):
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    template = Template.from_dict(data)
                    self._validate(template)
                    self.templates[template.id] = template
                except Exception as exc:            # noqa: BLE001
                    self.errors[path.name] = str(exc)

    def all(self) -> list[Template]:
        """All templates, sorted by name."""
        return sorted(self.templates.values(), key=lambda t: t.name.lower())

    def get(self, template_id: str) -> Template | None:
        return self.templates.get(template_id)

    @staticmethod
    def _validate(template: Template) -> None:
        if not template.sections:
            raise TemplateError("template has no sections")

        # Every character in every line must survive CP437 — this is
        # what guarantees generated NFOs can always be saved as .nfo.
        for section in template.sections:
            for line in (section.lines + section.header
                         + section.footer + [section.line]):
                try:
                    line.encode("cp437")
                except UnicodeEncodeError as exc:
                    raise TemplateError(
                        f"section '{section.id}' contains a character "
                        f"not in CP437: {line[exc.start:exc.end]!r}"
                    ) from exc

    ###########################################################################
    # Rendering
    ###########################################################################

    def render(
        self,
        template: Template,
        data: dict[str, str],
        disabled_sections: set[str] | None = None,
    ) -> str:
        """Render a template to final NFO text ("\n" line endings)."""
        disabled = disabled_sections or set()
        clean = {k: self._clean(v) for k, v in data.items()}

        out: list[str] = []

        for section in template.sections:
            if section.optional and section.id in disabled:
                continue

            if section.is_wrapped:
                rendered = self._render_wrapped(section, clean)
            else:
                rendered = [fill(line, clean) for line in section.lines]

            out.extend(rendered)

        return "\n".join(out)

    def render_sample(self, template: Template) -> str:
        """Render with built-in sample data (for gallery previews)."""
        return self.render(template, dict(SAMPLE_DATA))

    def _render_wrapped(self, section, data: dict[str, str]) -> list[str]:
        raw = data.get(section.field_id, "").strip()
        if not raw:
            return []

        wrapped: list[str] = []
        for paragraph in raw.split("\n"):
            if not paragraph.strip():
                wrapped.append("")
                continue
            wrapped.extend(
                textwrap.wrap(paragraph, width=section.wrap) or [""]
            )

        lines = [fill(line, data) for line in section.header]
        for text_line in wrapped:
            merged = dict(data)
            merged["line"] = text_line
            lines.append(fill(section.line, merged))
        lines.extend(fill(line, data) for line in section.footer)
        return lines

    ###########################################################################
    # Helpers
    ###########################################################################

    @staticmethod
    def _clean(value: str) -> str:
        """Normalize form input (strip trailing whitespace/newlines)."""
        return (value or "").replace("\r\n", "\n").rstrip()

    @staticmethod
    def default_value(raw_default: str) -> str:
        """Resolve special defaults (@today -> current date)."""
        if raw_default == "@today":
            return date.today().strftime("%m/%d/%Y")
        return raw_default
