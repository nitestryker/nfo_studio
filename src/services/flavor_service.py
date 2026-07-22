"""
flavor_service.py

Personality features: retro quotes / BBS taglines, a template
randomizer, a built-in gallery of classic-style NFO examples, and
the cracktro HTML page generator.
"""

from __future__ import annotations

import random

###############################################################################
# Retro quotes / BBS taglines
###############################################################################

TAGLINES: list[str] = [
    "Information wants to be free.",
    "We don't crack for profit, we crack for the challenge.",
    "Keeping the scene alive since the floppy days.",
    "0 day or no day.",
    "Ratios are for people who can't upload.",
    "If you can read this, your ANSI is working.",
    "Greetz fly out to everyone still dialing in.",
    "The medium is the message. The message is the release.",
    "80 columns ought to be enough for anybody.",
    "Made with love, courier fonts, and CP437.",
    "Real scene never dies, it just changes protocols.",
    "Elite is a state of mind, not an upload speed.",
    "Support the artists. Delete when tested.",
    "This release brought to you by too much caffeine.",
    "No leech, no lame, no lag.",
    "Dialing at 2400 baud so you don't have to.",
    "The best things in the scene are free.",
    "Respect to the ones who came before us.",
    "Handle with care — contains pure ASCII.",
    "Some things are worth staying up until 4am for.",
    "Quality over quantity, always.",
    "Trained on floppies, tempered by modems.",
    "Where we're going, we don't need GUIs.",
    "Keep it underground, keep it beautiful.",
]


def random_tagline() -> str:
    return random.choice(TAGLINES)


def random_taglines(count: int = 5) -> list[str]:
    return random.sample(TAGLINES, min(count, len(TAGLINES)))


###############################################################################
# Template randomizer
###############################################################################

# playful sample data pools for "surprise me" generation
_GROUPS = ["MYTH", "PHANTASM", "OBLIVION", "NEXUS", "VERTIGO", "ECLIPSE",
           "TITAN", "RIOT", "PARADOX", "ZENITH", "HAVOC", "MIRAGE"]
_RELEASES = ["Stellar Assault", "Neon Circuit", "Ghost Protocol",
             "Crystal Dawn", "Iron Horizon", "Velvet Static",
             "Midnight Cascade", "Turbo Overdrive", "Silent Vector"]
_CRACKERS = ["ZEROCOOL", "ACIDBURN", "PHREAK", "CEREAL", "NIKON",
             "LORDBYTE", "vX", "eS", "nB", "HELIX"]
_SUPPLIERS = ["THE PHANTOM", "INSIDER", "GHOST", "DEEPTHROAT", "ORACLE"]
_OSES = ["WINDOWS 98", "MS-DOS 6.22", "WINDOWS 95", "WINDOWS XP", "OS/2"]
_SIZES = ["36 x 1.44MB", "12 x 1.44MB", "1 x CD", "650 MB", "50 x 1.44MB"]


def random_release_data() -> dict[str, str]:
    """Generate a full set of playful sample field values."""
    from datetime import date

    group = random.choice(_GROUPS)
    return {
        "group": group,
        "release_name": random.choice(_RELEASES),
        "version": f"v{random.randint(1, 9)}.{random.randint(0, 9)}"
                   f"{random.randint(0, 9)}",
        "date": date.today().strftime("%m/%d/%Y"),
        "cracker": random.choice(_CRACKERS),
        "supplier": random.choice(_SUPPLIERS),
        "os": random.choice(_OSES),
        "size": random.choice(_SIZES),
        "format": "MP3 / 320kbps",
        "genre": random.choice(["ACTION", "DEMO", "PUZZLE", "STRATEGY"]),
        "website": f"www.{group.lower()}.scene",
        "email": f"{group.lower()}@elite.board",
        "description": "The long-awaited release is finally here. "
                       "Fully tested and ready to run.",
        "notes": "Unpack, install, enjoy. " + random_tagline(),
        "install": "1. Unzip  2. Run installer  3. Apply crack from /crack",
        "greets": " - ".join(random.sample(_GROUPS, 6)),
        "members": " - ".join(random.sample(_CRACKERS, 5)),
        "recruitment": "Seeking talented crackers and ASCII artists.",
        "contact": "Find us on the boards. No email.",
        "tracks": "01. Intro 02:14\n02. Main Theme 03:48\n03. Outro 01:59",
    }


###############################################################################
# Built-in NFO gallery
###############################################################################

# classic-style examples shipped for reference / learning.
# Built from CP437 byte values so the glyphs are authentic scene chars.
def _b(*byte_values: int) -> str:
    return bytes(byte_values).decode("cp437")

_FULL = _b(0xDB)       # full block
_LGT, _MED = _b(0xB0), _b(0xB1)   # light / medium shade
_DBL_TL, _DBL_TR = _b(0xC9), _b(0xBB)
_DBL_BL, _DBL_BR = _b(0xC8), _b(0xBC)
_DBL_H, _DBL_V = _b(0xCD), _b(0xBA)
_DBL_ML, _DBL_MR = _b(0xCC), _b(0xB9)


def _shade_banner() -> str:
    top = _FULL * 32
    def row(inner: str) -> str:
        pad = 32 - 8 - len(inner)
        left = pad // 2
        return (_FULL + _MED + _LGT + " " + inner.center(24)
                + " " + _LGT + _MED + _FULL)
    return "\n".join([
        top,
        _FULL + _MED + _LGT + " " * 26 + _LGT + _MED + _FULL,
        _FULL + _MED + _LGT + "T I T A N".center(26) + _LGT + _MED + _FULL,
        _FULL + _MED + _LGT + "- presents -".center(26) + _LGT + _MED + _FULL,
        _FULL + _MED + _LGT + " " * 26 + _LGT + _MED + _FULL,
        top,
    ])


def _double_info() -> str:
    W = 44
    inner = W - 2
    def line(text):
        return _DBL_V + text.ljust(inner)[:inner] + _DBL_V
    return "\n".join([
        _DBL_TL + _DBL_H * inner + _DBL_TR,
        _DBL_V + "E C L I P S E   D I V .".center(inner) + _DBL_V,
        _DBL_ML + _DBL_H * inner + _DBL_MR,
        line("  Release..: Ghost Protocol"),
        line("  Group....: ECLIPSE"),
        line("  Rating...: [*][*][*][*][ ]"),
        _DBL_BL + _DBL_H * inner + _DBL_BR,
    ])


GALLERY: list[dict[str, str]] = [
    {
        "title": "Minimal Classic",
        "style": "clean single box",
        "text": (
            "+----------------------------------------------------------+\n"
            "|                    P H A N T A S M                       |\n"
            "|                  proudly presents...                     |\n"
            "+----------------------------------------------------------+\n"
            "|  Release : Neon Circuit v1.20                            |\n"
            "|  Date    : 07/22/2026                                    |\n"
            "|  Cracker : ZEROCOOL                                      |\n"
            "+----------------------------------------------------------+\n"
            "|  greets: MYTH - OBLIVION - NEXUS - VERTIGO - ECLIPSE     |\n"
            "+----------------------------------------------------------+"
        ),
    },
    {"title": "Shade Banner", "style": "heavy block shading",
     "text": _shade_banner()},
    {"title": "Double-Line Info", "style": "double box with data table",
     "text": _double_info()},
]


def gallery() -> list[dict[str, str]]:
    return GALLERY


###############################################################################
# Cracktro HTML generator
###############################################################################

def make_cracktro(group: str = "MYTH", release: str = "Stellar Assault",
                  scroller: str = "", greets: str = "") -> str:
    """
    Generate a standalone cracktro HTML page: starfield background,
    bouncing logo, and a sine-wave scroller — all self-contained,
    no external assets.
    """
    group = group or "SCENE"
    release = release or "Untitled Release"
    if not scroller:
        scroller = (f"  {group} PROUDLY PRESENTS {release} ... "
                    f"{random_tagline()}  ... greetings to everyone "
                    f"keeping the scene alive ...   wrap around !!!  ")
    greets = greets or " - ".join(random.sample(_GROUPS, 6))

    # kept as a plain template so it's easy to read/tweak
    return _CRACKTRO_TEMPLATE.format(
        group=_esc(group),
        release=_esc(release),
        scroller=_esc_js(scroller),
        greets=_esc(greets),
    )


def _esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def _esc_js(s: str) -> str:
    return (s.replace("\\", "\\\\").replace('"', '\\"')
            .replace("\n", " "))


_CRACKTRO_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{group} - {release}</title>
<style>
  html, body {{
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    background: #000; font-family: "Courier New", monospace;
  }}
  canvas {{ display: block; }}
  #logo {{
    position: absolute; left: 0; top: 0;
    color: #33ff66; font-weight: bold; font-size: 48px;
    text-shadow: 0 0 8px #33ff66, 0 0 20px #14aa33;
    white-space: nowrap; pointer-events: none;
    letter-spacing: 4px;
  }}
  #sub {{
    position: absolute; left: 0; top: 54px;
    color: #aef; font-size: 16px; white-space: nowrap;
    letter-spacing: 2px; opacity: 0.85;
  }}
  #greets {{
    position: absolute; bottom: 70px; width: 100%;
    text-align: center; color: #ff66cc; font-size: 14px;
    letter-spacing: 3px; text-shadow: 0 0 6px #ff2299;
  }}
</style>
</head>
<body>
<canvas id="stars"></canvas>
<div id="logo">{group}</div>
<div id="sub">- {release} -</div>
<div id="greets">greets: {greets}</div>
<script>
// ---- starfield -----------------------------------------------------------
const canvas = document.getElementById("stars");
const ctx = canvas.getContext("2d");
let W, H, stars = [];
function resize() {{
  W = canvas.width = window.innerWidth;
  H = canvas.height = window.innerHeight;
  stars = [];
  for (let i = 0; i < 240; i++) {{
    stars.push({{ x: Math.random()*W, y: Math.random()*H,
                  z: Math.random()*2 + 0.4 }});
  }}
}}
window.addEventListener("resize", resize); resize();

// ---- bouncing logo -------------------------------------------------------
const logo = document.getElementById("logo");
const sub = document.getElementById("sub");
let lx = 60, ly = 80, vx = 2.2, vy = 1.7;

// ---- sine scroller -------------------------------------------------------
const scrollText = "{scroller}";
let scrollX = 0;
let t = 0;

function frame() {{
  // stars
  ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
  for (const s of stars) {{
    s.x -= s.z * 1.6;
    if (s.x < 0) {{ s.x = W; s.y = Math.random()*H; }}
    const size = s.z;
    const shade = Math.min(255, 120 + s.z*70)|0;
    ctx.fillStyle = "rgb("+shade+","+shade+","+shade+")";
    ctx.fillRect(s.x, s.y, size, size);
  }}

  // bouncing logo
  const lw = logo.offsetWidth, lh = logo.offsetHeight;
  lx += vx; ly += vy;
  if (lx <= 0 || lx + lw >= W) vx = -vx;
  if (ly <= 0 || ly + lh + 30 >= H) vy = -vy;
  logo.style.transform = "translate("+lx+"px,"+ly+"px)";
  sub.style.transform = "translate("+lx+"px,"+ly+"px)";

  // sine scroller along the bottom
  ctx.font = "bold 26px 'Courier New', monospace";
  ctx.textBaseline = "middle";
  t += 0.05;
  const baseY = H - 34;
  let x = W - scrollX;
  for (let i = 0; i < scrollText.length; i++) {{
    const ch = scrollText[i];
    const cw = ctx.measureText(ch).width;
    if (x > -cw && x < W) {{
      const y = baseY + Math.sin((x/60) + t) * 18;
      const hue = (x*0.6 + t*40) % 360;
      ctx.fillStyle = "hsl("+hue+",100%,65%)";
      ctx.fillText(ch, x, y);
    }}
    x += cw;
  }}
  const total = ctx.measureText(scrollText).width;
  scrollX += 2.4;
  if (scrollX > total + W) scrollX = 0;

  requestAnimationFrame(frame);
}}
frame();
</script>
</body>
</html>
"""
