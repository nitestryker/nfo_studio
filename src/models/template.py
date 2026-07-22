"""
template.py

The Template model.

A template is loaded from a JSON file in templates/ and describes:

  - metadata      : id, name, style, author, description, width
  - fields        : the form inputs the Composer shows for it
  - sections      : the building blocks that render into the final NFO

Section kinds
-------------
static   : fixed "lines" with inline {field} placeholders
           (padding via Python format specs, e.g. {release_name:<58})
wrapped  : one multiline field, word-wrapped to "wrap" columns, each
           line emitted through "line" (with {line} placeholder),
           optionally surrounded by "header" / "footer" lines

Sections marked "optional": true can be toggled off in the Composer;
wrapped sections are skipped automatically when their field is empty.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TemplateField:
    """One Composer form input."""

    id: str
    label: str
    multiline: bool = False
    default: str = ""       # "@today" -> filled with the current date
    hint: str = ""


@dataclass
class TemplateSection:
    """One building block of the rendered NFO."""

    id: str
    label: str
    optional: bool = False

    # static sections
    lines: list[str] = field(default_factory=list)

    # wrapped sections
    field_id: str = ""      # JSON key: "field"
    wrap: int = 70
    line: str = "{line}"
    header: list[str] = field(default_factory=list)
    footer: list[str] = field(default_factory=list)

    @property
    def is_wrapped(self) -> bool:
        return bool(self.field_id)


@dataclass
class Template:
    """A complete NFO template."""

    id: str
    name: str
    style: str = ""
    author: str = "NFO Studio"
    description: str = ""
    width: int = 80
    fields: list[TemplateField] = field(default_factory=list)
    sections: list[TemplateSection] = field(default_factory=list)

    def field_ids(self) -> list[str]:
        return [f.id for f in self.fields]

    def optional_sections(self) -> list[TemplateSection]:
        return [s for s in self.sections if s.optional]

    ###########################################################################
    # Construction from JSON
    ###########################################################################

    @classmethod
    def from_dict(cls, data: dict) -> "Template":
        fields = [
            TemplateField(
                id=f["id"],
                label=f.get("label", f["id"].replace("_", " ").title()),
                multiline=bool(f.get("multiline", False)),
                default=f.get("default", ""),
                hint=f.get("hint", ""),
            )
            for f in data.get("fields", [])
        ]

        sections = [
            TemplateSection(
                id=s["id"],
                label=s.get("label", s["id"].replace("_", " ").title()),
                optional=bool(s.get("optional", False)),
                lines=list(s.get("lines", [])),
                field_id=s.get("field", ""),
                wrap=int(s.get("wrap", 70)),
                line=s.get("line", "{line}"),
                header=list(s.get("header", [])),
                footer=list(s.get("footer", [])),
            )
            for s in data.get("sections", [])
        ]

        return cls(
            id=data["id"],
            name=data.get("name", data["id"]),
            style=data.get("style", ""),
            author=data.get("author", "NFO Studio"),
            description=data.get("description", ""),
            width=int(data.get("width", 80)),
            fields=fields,
            sections=sections,
        )
