"""
constants.py

Application-wide constants for NFO Studio.

Keeping these values in one place makes them easy to
maintain and prevents magic numbers throughout the project.
"""

import sys
from pathlib import Path

###############################################################################
# Application Information
###############################################################################

APP_NAME: str = "NFO Studio"
APP_VERSION: str = "1.0.0"
APP_BUILD: str = "Build 10"

FULL_APP_NAME: str = f"{APP_NAME} v{APP_VERSION} ({APP_BUILD})"

###############################################################################
# Window Settings
###############################################################################

WINDOW_WIDTH: int = 1280
WINDOW_HEIGHT: int = 800

MIN_WINDOW_WIDTH: int = 1000
MIN_WINDOW_HEIGHT: int = 700

###############################################################################
# Directories
###############################################################################
#
# Two roots are needed so the app works both from source and as a
# frozen PyInstaller executable:
#
#   BUNDLE_ROOT  - read-only bundled resources (templates, default config).
#                  Under PyInstaller this is the temp _MEIPASS dir; from
#                  source it's the project root.
#   DATA_ROOT    - writable user data (settings, logs, exports, plugins).
#                  Next to the executable when frozen; project root
#                  from source.

_FROZEN = getattr(sys, "frozen", False)

if _FROZEN:
    BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    DATA_ROOT = Path(sys.executable).parent
else:
    BUNDLE_ROOT = Path(__file__).resolve().parents[2]
    DATA_ROOT = BUNDLE_ROOT

# Backwards-compatible alias (older code referenced PROJECT_ROOT).
PROJECT_ROOT = DATA_ROOT

# Read-only bundled resources
ASSETS_DIR = BUNDLE_ROOT / "assets"
TEMPLATE_DIR = BUNDLE_ROOT / "templates"

# Writable user data
CONFIG_DIR = DATA_ROOT / "config"
LOG_DIR = DATA_ROOT / "logs"
EXPORT_DIR = DATA_ROOT / "exports"
PLUGIN_DIR = DATA_ROOT / "plugins"

###############################################################################
# Files
###############################################################################

SETTINGS_FILE = CONFIG_DIR / "settings.json"
LOG_FILE = LOG_DIR / "nfo_studio.log"

###############################################################################
# Theme
###############################################################################

DEFAULT_THEME = "scene"