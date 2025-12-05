from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import json
import time
from .logger import logger, sanitize, truncate


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Read request body
        body_bytes = await request.body()
        try:
            body = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
        except:
            body = body_bytes.decode("utf-8") if body_bytes else ""
        sanitized_body = sanitize(body) if isinstance(body, dict) else body
        sanitized_headers = sanitize(dict(request.headers))
        sanitized_query = sanitize(dict(request.query_params))

        logger.info(
            f"Incoming: {request.method} {request.url}\n"
            f"Headers: {json.dumps(sanitized_headers, indent=2)}\n"
            f"Query: {json.dumps(sanitized_query, indent=2)}\n"
            f"Body: {sanitized_body}"
        )

        # Restore request body for downstream
        async def receive():
            return {"type": "http.request", "body": body_bytes}

        request._receive = receive

        # Call next endpoint
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"Request error: {e}")
            raise e

        # Only handle JSON/text responses safely
        resp_body = b""
        if "application/json" in response.headers.get("content-type", ""):
            async for chunk in response.body_iterator:
                resp_body += chunk

            # Wrap in async generator for proper streaming
            async def body_iterator_gen(resp_bytes: bytes):
                yield resp_bytes

            response.body_iterator = body_iterator_gen(resp_body)

            try:
                resp_data = json.loads(resp_body.decode("utf-8"))
            except:
                resp_data = resp_body.decode("utf-8")
            sanitized_resp = (
                sanitize(resp_data) if isinstance(resp_data, dict) else resp_data
            )
            resp_str = truncate(
                json.dumps(sanitized_resp, indent=2)
                if isinstance(sanitized_resp, dict)
                else str(sanitized_resp)
            )
        else:
            resp_str = "<non-json response>"

        process_time = (time.time() - start_time) * 1000
        logger.info(
            f"Completed {request.method} {request.url} "
            f"Status: {response.status_code} "
            f"Time: {process_time:.2f}ms\n"
            f"Response: {resp_str}"
        )
        logger.info("=" * 80)

        return response
