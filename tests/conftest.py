"""Shared pytest fixtures for NFO Studio's core-service tests.

These tests cover the headless service layer (file I/O, templates,
export, blocks/projects) — no GUI required, so they run fast and in CI.
"""
import sys
from pathlib import Path

# make `src` importable when running pytest from the repo root
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest


@pytest.fixture
def sample_nfo() -> str:
    """A small but representative CP437 scene NFO (LF line endings)."""
    return (
        "\u2554" + "\u2550" * 38 + "\u2557\n"
        "\u2551" + " MYTH proudly presents ".center(38) + "\u2551\n"
        "\u2560" + "\u2550" * 38 + "\u2563\n"
        "\u2551  Release..: Stellar Assault v2.16   " + "\u2551\n"
        "\u2551  Cracker..: ZEROCOOL                 " + "\u2551\n"
        "\u255a" + "\u2550" * 38 + "\u255d"
    )
