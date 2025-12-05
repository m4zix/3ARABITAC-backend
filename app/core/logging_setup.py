from fastapi import FastAPI, Request, Response
import time
import json
from .logger import logger, sanitize, truncate


def setup_logging(app: FastAPI):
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

        resp_sanitized = (
            sanitize(resp_data) if isinstance(resp_data, dict) else resp_data
        )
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

        logger.info("=" * 80)
        logger.info("=" * 80)
        return response
