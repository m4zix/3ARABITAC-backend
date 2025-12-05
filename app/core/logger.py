import logging
from logging.handlers import TimedRotatingFileHandler
import os
from datetime import datetime

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

SENSITIVE_FIELDS = {"password", "token", "authorization", "new_password"}


class DailyFileHandler(TimedRotatingFileHandler):
    """Daily rotating file handler."""

    def __init__(self, log_dir: str, **kwargs):
        self.log_dir = log_dir
        self.baseFilename = self._get_logfile_path()
        super().__init__(
            self.baseFilename, when="midnight", interval=1, backupCount=30, **kwargs
        )

    def _get_logfile_path(self):
        today = datetime.now().strftime("%Y-%m-%d")
        return os.path.join(self.log_dir, f"{today}.log")

    def doRollover(self):
        self.baseFilename = self._get_logfile_path()
        super().doRollover()


def sanitize(data):
    if isinstance(data, dict):
        return {k: ("***" if k.lower() in SENSITIVE_FIELDS else sanitize(v)) for k, v in data.items()}
    elif isinstance(data, list):
        return [sanitize(i) for i in data]
    return data


def truncate(data: str, limit: int = 1000) -> str:
    return data if len(data) <= limit else data[:limit] + "...(truncated)"


def get_logger(name="app_logger"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    file_handler = DailyFileHandler(LOG_DIR)
    file_handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


logger = get_logger()
