
import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler


LOG_DIR = Path(__file__).resolve().parent / "logs"

LOG_DIR.mkdir(exist_ok=True)


logger = logging.getLogger("weather_api")

logger.setLevel(logging.INFO)
logger.propagate = False


formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)


if not logger.handlers:

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(formatter)


    file_handler = RotatingFileHandler(
        LOG_DIR / "app.log",
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)


    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
