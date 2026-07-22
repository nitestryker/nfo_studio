"""
main.py

Entry point for NFO Studio.
"""

from __future__ import annotations

from src.app.application import Application


def main() -> None:
    """
    Launch NFO Studio.
    """

    app = Application()
    app.run()


if __name__ == "__main__":
    main()