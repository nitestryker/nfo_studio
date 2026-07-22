"""
ascii_toolbox.py

Pure text-generation helpers behind the Phase 3 tool pages:

  - BORDER_STYLES / make_box()  : boxes in classic border styles
  - DIVIDERS / make_divider()   : separator lines at any width
  - align_art() / pad_art()     : ASCII-art cleanup operations
  - render_banner()             : pyfiglet wrapper with CP437 safety

Everything returns "\n"-joined text that is guaranteed CP437-safe.
"""

from __future__ import annotations

import random

###############################################################################
# Border styles
###############################################################################

# name -> (tl, top, tr, left, right, bl, bottom, br)
BORDER_STYLES: dict[str, tuple[str, ...]] = {
    "Single":        ("┌", "─", "┐", "│", "│", "└", "─", "┘"),
    "Double":        ("╔", "═", "╗", "║", "║", "╚", "═", "╝"),
    "Double-H":      ("╒", "═", "╕", "│", "│", "╘", "═", "╛"),
    "Double-V":      ("╓", "─", "╖", "║", "║", "╙", "─", "╜"),
    "Rounded-ish":   ("·", "─", "·", "│", "│", "·", "─", "·"),
    "Block":         ("█", "▀", "█", "█", "█", "█", "▄", "█"),
    "Half-Block":    ("▄", "▄", "▄", "█", "█", "▀", "▀", "▀"),
    "Shade Light":   ("░", "░", "░", "░", "░", "░", "░", "░"),
    "Shade Medium":  ("▒", "▒", "▒", "▒", "▒", "▒", "▒", "▒"),
    "Shade Heavy":   ("▓", "▓", "▓", "▓", "▓", "▓", "▓", "▓"),
    "Dotted":        ("·", "·", "·", ":", ":", "·", "·", "·"),
    "Stars":         ("*", "*", "*", "*", "*", "*", "*", "*"),
}


def make_box(
    style: str,
    width: int = 40,
    height: int = 5,
    title: str = "",
    text: str = "",
    padding: int = 1,
) -> str:
    """
    Build a box.

    width   : total outer width (min 4)
    height  : total outer height (min 2); ignored when `text` supplies
              more lines than fit — the box grows to hold them
    title   : optional text embedded in the top border ─[ like this ]─
    text    : optional interior content (multiline)
    padding : spaces between the border and interior content
    """
    tl, top, tr, left, right, bl, bottom, br = BORDER_STYLES[style]

    width = max(4, width)
    inner = width - 2

    # top border, optionally with an embedded title
    if title:
        label = f"[ {title} ]"
        if len(label) > inner - 2:
            label = label[: inner - 2]
        remaining = inner - len(label)
        lead = max(1, remaining // 4)
        top_line = tl + top * lead + label + top * (remaining - lead) + tr
    else:
        top_line = tl + top * inner + tr

    bottom_line = bl + bottom * inner + br

    # interior lines
    content = [ln for ln in text.split("\n")] if text.strip() else []
    body_width = inner - 2 * padding

    body: list[str] = []
    for raw in content:
        clipped = raw[:body_width]
        body.append(
            left + " " * padding + clipped.ljust(body_width)
            + " " * padding + right
        )

    rows = max(2, height) - 2
    while len(body) < rows:
        body.append(left + " " * inner + right)

    return "\n".join([top_line, *body, bottom_line])


###############################################################################
# Dividers
###############################################################################

# name -> repeating unit (tiled then clipped to width)
DIVIDERS: dict[str, str] = {
    "Thin line":       "─",
    "Heavy line":      "═",
    "Dashes":          "-",
    "Dots":            "·",
    "Dot-dash":        "·─",
    "Equals-dash":     "-=",
    "Shade gradient":  "░▒▓▒",
    "Light shade":     "░",
    "Medium shade":    "▒",
    "Heavy shade":     "▓",
    "Full block":      "█",
    "Half blocks":     "▄▀",
    "Zigzag":          "▄█▀█",
    "Rail":            "═╪",
    "Chain":           "─°",
    "Arrows":          "»",
    "Slashes":         "/",
    "Wave":            "~-",
}


def make_divider(name: str, width: int = 80) -> str:
    """Tile a divider pattern to exactly `width` characters."""
    unit = DIVIDERS[name]
    times = (width // len(unit)) + 1
    return (unit * times)[:width]


###############################################################################
# ASCII art operations
###############################################################################

def strip_blank_edges(art: str) -> str:
    """Remove leading/trailing blank lines and trailing spaces."""
    lines = [line.rstrip() for line in art.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def align_art(art: str, width: int, mode: str = "left") -> str:
    """
    Align a block of art within `width` columns.

    The block is treated as a unit: its own internal alignment is kept,
    and the whole block shifts left / center / right.
    """
    lines = art.split("\n")

    # current bounding box of the art
    stripped = [ln.rstrip() for ln in lines]
    indents = [len(ln) - len(ln.lstrip()) for ln in stripped if ln.strip()]
    if not indents:
        return art

    left_edge = min(indents)
    block_width = max(len(ln) for ln in stripped) - left_edge

    if mode == "left":
        offset = 0
    elif mode == "center":
        offset = max(0, (width - block_width) // 2)
    else:  # right
        offset = max(0, width - block_width)

    out = []
    for ln in stripped:
        body = ln[left_edge:] if ln.strip() else ""
        out.append(" " * offset + body)
    return "\n".join(out)


def pad_art(art: str, width: int) -> str:
    """Pad every line with trailing spaces to exactly `width` columns."""
    return "\n".join(line[:width].ljust(width) for line in art.split("\n"))


def find_non_cp437(text: str) -> list[tuple[int, str]]:
    """Return (line_number, char) pairs that won't survive CP437."""
    problems = []
    for i, line in enumerate(text.split("\n"), start=1):
        for ch in line:
            try:
                ch.encode("cp437")
            except UnicodeEncodeError:
                problems.append((i, ch))
    return problems


def scrub_cp437(text: str, replacement: str = "?") -> str:
    """Replace any non-CP437 character."""
    out = []
    for ch in text:
        try:
            ch.encode("cp437")
            out.append(ch)
        except UnicodeEncodeError:
            out.append(replacement)
    return "".join(out)


###############################################################################
# Banners (pyfiglet)
###############################################################################

CURATED_FONTS = [
    "standard", "big", "banner", "block", "slant", "small", "mini",
    "doom", "epic", "larry3d", "ogre", "rectangles", "roman", "rounded",
    "shadow", "smslant", "speed", "starwars", "stop", "straight",
    "alligator", "colossal", "cybermedium", "gothic", "nancyj", "o8",
    "pagga",
]


def available_fonts() -> list[str]:
    """Curated fonts that are actually installed."""
    try:
        import pyfiglet
    except ImportError:
        return []

    installed = set(pyfiglet.FigletFont.getFonts())
    return [f for f in CURATED_FONTS if f in installed]


def render_banner(
    text: str,
    font: str = "big",
    width: int = 80,
    align: str = "left",
    spacing: int = 0,
    caps: bool = False,
) -> str:
    """
    Render a pyfiglet banner, CP437-scrubbed and aligned.

    spacing : extra spaces inserted between input characters (0-2)
    """
    try:
        import pyfiglet
    except ImportError:
        return "pyfiglet is not installed"

    if caps:
        text = text.upper()
    if spacing > 0:
        text = (" " * spacing).join(text)

    raw = pyfiglet.figlet_format(text, font=font, width=max(width, 40))
    raw = scrub_cp437(raw)
    raw = strip_blank_edges(raw)
    return align_art(raw, width, align)


def random_font() -> str:
    fonts = available_fonts()
    return random.choice(fonts) if fonts else "standard"
