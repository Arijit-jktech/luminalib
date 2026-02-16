import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp
from contextvars import ContextVar
from typing import Optional
import logging

from .logging_config import request_id_var


logger = logging.getLogger("luminalib.request")


class RequestTracerMiddleware(BaseHTTPMiddleware):
    """Middleware to attach a request id, measure timing, and log request/response traces.

    Adds `X-Request-ID` response header and stores the id in a ContextVar so
    it appears in structured logs via `RequestIDFilter`.
    """

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        # set in contextvar for logging filter
        request_id_var.set(request_id)

        method = request.method
        path = request.url.path
        client = request.client.host if request.client else "-"

        start = time.perf_counter()
        logger.info("request.start %s %s", method, path, extra={"client": client})

        try:
            response = await call_next(request)
        except Exception as exc:
            elapsed = (time.perf_counter() - start) * 1000.0
            logger.exception("request.error %s %s elapsed_ms=%.2f", method, path, elapsed)
            raise

        elapsed = (time.perf_counter() - start) * 1000.0
        response.headers.setdefault("X-Request-ID", request_id)
        logger.info(
            "request.finish %s %s status=%d elapsed_ms=%.2f",
            method,
            path,
            response.status_code,
            elapsed,
        )

        return response
