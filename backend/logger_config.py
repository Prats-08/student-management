
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

# Create logs directory if it doesn't exist
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

# Log format
LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | "
    "%(name)s | %(message)s"
)

formatter = logging.Formatter(LOG_FORMAT)

# File handler (5 MB per file, keep 5 backups)
file_handler = RotatingFileHandler(
    LOG_DIR / "app.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=5
)
file_handler.setFormatter(formatter)

# Configure application logger
logger = logging.getLogger("employee_management")
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.propagate = False
