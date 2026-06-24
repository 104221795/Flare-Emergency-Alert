import logging
from logging.handlers import RotatingFileHandler
import os
import sys
from dotenv import load_dotenv

# Create logs directory at repository root: ../logs
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_DIR = os.path.join(BASE, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "a20_app.log")

# Load environment from .env at repo root
load_dotenv(os.path.join(BASE, ".env"))

# Get log level from environment
LOG_LEVEL_STR = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_LEVEL = getattr(logging, LOG_LEVEL_STR, logging.INFO)

formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")


def _build_file_handler():
    try:
        handler = RotatingFileHandler(LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3)
    except OSError:
        return None

    handler.setFormatter(formatter)
    handler.setLevel(LOG_LEVEL)
    return handler


file_handler = _build_file_handler()

# Console handler for development / debugging
console_handler = logging.StreamHandler(stream=sys.stdout)
console_handler.setFormatter(formatter)
console_handler.setLevel(LOG_LEVEL)

def get_logger(name: str):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(LOG_LEVEL)
        if file_handler is not None:
            logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    logger.propagate = False

    return logger
