import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.monitoring.metrics import REQUEST_COUNT, REQUEST_LATENCY


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/metrics":
            return await call_next(request)

        REQUEST_COUNT.inc()
        start_time = time.perf_counter()
        try:
            return await call_next(request)
        finally:
            REQUEST_LATENCY.observe(time.perf_counter() - start_time)
