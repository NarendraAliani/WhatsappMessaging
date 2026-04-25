"""Central logging setup used across the application."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from utils.config import LOG_DIR


def setup_logger() -> logging.Logger:
    """Build a file + console logger for the app."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("whatsapp_messaging")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        LOG_DIR / "app.log",
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    logger.propagate = False

    return logger
