import logging

from pathlib import Path

from logging.handlers import RotatingFileHandler


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "outputs" / "logs"


def setup_logger():
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )
    logger = logging.getLogger(
        "student_analytics"
    )
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = RotatingFileHandler(
            LOG_DIR / "application.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8"
        )
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
    return logger
