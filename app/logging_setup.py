# logging_setup.py
import logging
from logging.handlers import TimedRotatingFileHandler
import os
from fastapi import FastAPI, Request, Response
import time
import json
from datetime import datetime

# ---------- Logger setup ----------
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

SENSITIVE_FIELDS = {"password", "token", "authorization", "new_password"}


class DailyFileHandler(TimedRotatingFileHandler):
    """A rotating file handler that creates a new file each day with the date as filename."""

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
        """Override rollover to update filename daily."""
        self.baseFilename = self._get_logfile_path()
        super().doRollover()


def sanitize(data):
    """Recursively mask sensitive fields in dicts or lists."""
    if isinstance(data, dict):
        return {
            k: ("***" if k.lower() in SENSITIVE_FIELDS else sanitize(v))
            for k, v in data.items()
        }
    elif isinstance(data, list):
        return [sanitize(i) for i in data]
    return data


def truncate(data: str, limit: int = 1000) -> str:
    return data if len(data) <= limit else data[:limit] + "...(truncated)"


logger = logging.getLogger("app_logger")
logger.setLevel(logging.INFO)

# Only file handler, no console output
file_handler = DailyFileHandler(LOG_DIR)
file_handler.setLevel(logging.INFO)

formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)

# ---------- FastAPI app ----------
app = FastAPI()


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    # Request body
    try:
        body_bytes = await request.body()
        body = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
    except Exception:
        body = body_bytes.decode("utf-8") if body_bytes else ""

    body_sanitized = sanitize(body) if isinstance(body, dict) else body
    query_sanitized = sanitize(dict(request.query_params))
    headers_sanitized = sanitize(dict(request.headers))

    logger.info(
        f"Incoming request: {request.method} {request.url}\n"
        f"Headers: {json.dumps(headers_sanitized, indent=2)}\n"
        f"Query: {json.dumps(query_sanitized, indent=2)}\n"
        f"Body: {json.dumps(body_sanitized, indent=2) if isinstance(body_sanitized, dict) else body_sanitized}"
    )

    try:
        response = await call_next(request)
    except Exception as e:
        logger.error(f"Request error: {e}")
        # Add separator line for error log as well
        logger.info("=" * 80)
        raise e

    process_time = (time.time() - start_time) * 1000

    # Read response body safely
    resp_body = b""
    async for chunk in response.body_iterator:
        resp_body += chunk

    response = Response(
        content=resp_body,
        status_code=response.status_code,
        headers=dict(response.headers),
        media_type=response.media_type,
    )

    try:
        resp_data = json.loads(resp_body.decode("utf-8")) if resp_body else {}
    except Exception:
        resp_data = resp_body.decode("utf-8") if resp_body else ""

    resp_sanitized = sanitize(resp_data) if isinstance(resp_data, dict) else resp_data
    resp_str = truncate(
        json.dumps(resp_sanitized, indent=2)
        if isinstance(resp_sanitized, dict)
        else str(resp_sanitized)
    )

    logger.info(
        f"Completed request: {request.method} {request.url} "
        f"Status: {response.status_code} Time: {process_time:.2f}ms "
        f"Response: {resp_str}"
    )

    # Add separator line after each request log
    logger.info("=" * 80)
    logger.info("=" * 80)
    return response
