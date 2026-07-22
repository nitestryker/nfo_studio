"""
block.py

Section blocks for Builder mode.

A Block is one piece of an NFO being assembled: a banner, an info
table, a box, a divider, free text, or blank spacing. Each block has
a type, a params dict, and renders itself to CP437-safe text via the
ascii_toolbox service.

BLOCK_TYPES describes every available type: its display name, icon,
default params, and which editor controls the Builder page shows.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from src.services import ascii_toolbox as toolbox

###############################################################################
# Type registry
###############################################################################

# param spec kinds the Builder's block editor knows how to render:
#   text        : single-line entry
#   multiline   : text box
#   int         : spinbox            (extra: min, max)
#   choice      : combobox           (extra: options)
#   bool        : toggle
#   align       : left/center/right chips

BLOCK_TYPES: dict[str, dict] = {
    "banner": {
        "name": "Banner",
        "icon": "▛",
        "defaults": {
            "text": "GROUP", "font": "big", "width": 80,
            "align": "center", "spacing": 0, "caps": True,
        },
        "params": [
            ("text", "Banner text", "text", {}),
            ("font", "Font", "choice",
             {"options": lambda: toolbox.available_fonts() or ["standard"]}),
            ("width", "Width", "int", {"min": 40, "max": 200}),
            ("align", "Alignment", "align", {}),
            ("spacing", "Letter spacing", "int", {"min": 0, "max": 3}),
            ("caps", "All caps", "bool", {}),
        ],
    },
    "info": {
        "name": "Info Rows",
        "icon": "≡",
        "defaults": {
            "rows": "Release: \nDate: \nCracker: \nOS: \nSize: ",
            "width": 80, "label_width": 14,
        },
        "params": [
            ("rows", "Rows (one per line, 'Label: value')", "multiline", {}),
            ("width", "Width", "int", {"min": 30, "max": 200}),
            ("label_width", "Label column", "int", {"min": 6, "max": 30}),
        ],
    },
    "box": {
        "name": "Box",
        "icon": "▣",
        "defaults": {
            "style": "Double", "width": 80, "height": 5,
            "title": "", "text": "",
        },
        "params": [
            ("style", "Border style", "choice",
             {"options": lambda: list(toolbox.BORDER_STYLES)}),
            ("width", "Width", "int", {"min": 8, "max": 200}),
            ("height", "Height", "int", {"min": 2, "max": 60}),
            ("title", "Title (top border)", "text", {}),
            ("text", "Interior text", "multiline", {}),
        ],
    },
    "divider": {
        "name": "Divider",
        "icon": "─",
        "defaults": {"pattern": "Shade gradient", "width": 80},
        "params": [
            ("pattern", "Pattern", "choice",
             {"options": lambda: list(toolbox.DIVIDERS)}),
            ("width", "Width", "int", {"min": 8, "max": 200}),
        ],
    },
    "text": {
        "name": "Text",
        "icon": "¶",
        "defaults": {"text": "", "align": "left", "width": 80, "wrap": True},
        "params": [
            ("text", "Text", "multiline", {}),
            ("align", "Alignment", "align", {}),
            ("width", "Width", "int", {"min": 20, "max": 200}),
            ("wrap", "Word-wrap to width", "bool", {}),
        ],
    },
    "spacer": {
        "name": "Spacer",
        "icon": "␣",
        "defaults": {"lines": 1},
        "params": [
            ("lines", "Blank lines", "int", {"min": 1, "max": 20}),
        ],
    },
}


###############################################################################
# Block
###############################################################################

@dataclass
class Block:
    """One building block of an assembled NFO."""

    type: str
    params: dict = field(default_factory=dict)
    enabled: bool = True
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    @classmethod
    def create(cls, block_type: str) -> "Block":
        """New block with the type's default params."""
        spec = BLOCK_TYPES[block_type]
        return cls(type=block_type, params=dict(spec["defaults"]))

    ###########################################################################
    # Presentation helpers
    ###########################################################################

    @property
    def icon(self) -> str:
        return BLOCK_TYPES.get(self.type, {}).get("icon", "?")

    @property
    def type_name(self) -> str:
        return BLOCK_TYPES.get(self.type, {}).get("name", self.type)

    def summary(self) -> str:
        """Short description for the block list."""
        p = self.params
        if self.type == "banner":
            return p.get("text", "") or "(empty)"
        if self.type == "divider":
            return p.get("pattern", "")
        if self.type == "box":
            return p.get("title", "") or p.get("style", "")
        if self.type == "info":
            first = (p.get("rows", "") or "").split("\n")[0]
            return first[:26] or "(empty)"
        if self.type == "text":
            first = (p.get("text", "") or "").strip().split("\n")[0]
            return first[:26] or "(empty)"
        if self.type == "spacer":
            n = p.get("lines", 1)
            return f"{n} blank line{'s' if n != 1 else ''}"
        return ""

    ###########################################################################
    # Rendering
    ###########################################################################

    def render(self) -> str:
        """Render this block to text ("\n" endings, CP437-safe)."""
        if not self.enabled:
            return ""

        try:
            return self._render_inner()
        except Exception:                       # noqa: BLE001
            return f"[ block '{self.type_name}' failed to render ]"

    def _render_inner(self) -> str:
        p = self.params

        if self.type == "banner":
            return toolbox.render_banner(
                p.get("text", "") or " ",
                font=p.get("font", "big"),
                width=int(p.get("width", 80)),
                align=p.get("align", "center"),
                spacing=int(p.get("spacing", 0)),
                caps=bool(p.get("caps", True)),
            )

        if self.type == "info":
            return self._render_info()

        if self.type == "box":
            return toolbox.make_box(
                p.get("style", "Double"),
                width=int(p.get("width", 80)),
                height=int(p.get("height", 5)),
                title=p.get("title", ""),
                text=p.get("text", ""),
            )

        if self.type == "divider":
            return toolbox.make_divider(
                p.get("pattern", "Thin line"), int(p.get("width", 80)))

        if self.type == "text":
            return self._render_text()

        if self.type == "spacer":
            return "\n".join([""] * int(p.get("lines", 1)))

        return ""

    def _render_info(self) -> str:
        p = self.params
        width = int(p.get("width", 80))
        label_w = int(p.get("label_width", 14))
        value_w = max(1, width - label_w - 6)

        out = []
        for raw in (p.get("rows", "") or "").split("\n"):
            if not raw.strip():
                continue
            label, _, value = raw.partition(":")
            label = label.strip()
            value = value.strip()
            row = ("  " + (label + " ").ljust(label_w, ".")
                   + ": " + value[:value_w])
            out.append(row)
        return "\n".join(out)

    def _render_text(self) -> str:
        import textwrap

        p = self.params
        width = int(p.get("width", 80))
        raw = toolbox.scrub_cp437(p.get("text", "") or "")

        if bool(p.get("wrap", True)):
            lines: list[str] = []
            for paragraph in raw.split("\n"):
                if not paragraph.strip():
                    lines.append("")
                    continue
                lines.extend(textwrap.wrap(paragraph, width=width) or [""])
            raw = "\n".join(lines)

        return toolbox.align_art(raw, width, p.get("align", "left")) \
            if raw.strip() else raw

    ###########################################################################
    # Serialization
    ###########################################################################

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "enabled": self.enabled,
            "params": self.params,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Block":
        block_type = data.get("type", "text")
        spec = BLOCK_TYPES.get(block_type, BLOCK_TYPES["text"])

        params = dict(spec["defaults"])
        params.update(data.get("params", {}))

        return cls(
            type=block_type if block_type in BLOCK_TYPES else "text",
            params=params,
            enabled=bool(data.get("enabled", True)),
        )
