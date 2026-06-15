import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from core.logging import get_logger

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info("Request started | %s %s", request.method, request.url.path)

        response = await call_next(request)

        process_time = round((time.time() - start_time) * 1000, 2)
        logger.info(
            "Request completed | %s %s | Status: %s | Duration: %sms",
            request.method,
            request.url.path,
            response.status_code,
            process_time,
        )
        return response
