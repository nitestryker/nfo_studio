"""
logger.py

Configures the application logging system.

All modules should use the application's logger instead
of calling print().
"""

from __future__ import annotations

import logging
from pathlib import Path

from src.app.constants import LOG_DIR, LOG_FILE


def setup_logger() -> logging.Logger:
    """
    Configure and return the application's logger.

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """

    # Ensure the logs directory exists
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("nfo_studio")

    # Prevent duplicate handlers if called more than once
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Log to file
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    # Log to console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info("=" * 60)
    logger.info("Starting NFO Studio")
    logger.info("=" * 60)

    return logger