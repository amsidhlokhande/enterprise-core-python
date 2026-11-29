"""
FastAPI Middleware for Request/Response Latency Tracking and Correlation Traceability.
"""
import time
import uuid
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("access_audit")

class FastAPILatencyMiddleware(BaseHTTPMiddleware):
    """
    Middleware injecting/propagating X-Correlation-ID and measuring millisecond latency X-Response-Time-Ms.
    """
    async def dispatch(self, request: Request, call_next) -> Response:
        correlation_id = request.headers.get("X-Correlation-ID")
        if not correlation_id:
            correlation_id = str(uuid.uuid4())
        
        request.state.correlation_id = correlation_id
        start_time = time.perf_counter()

        response = await call_next(request)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Response-Time-Ms"] = str(duration_ms)

        extra_data = {
            "correlation_id": correlation_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms
        }
        logger.info(
            f"Request completed: {request.method} {request.url.path} -> {response.status_code} in {duration_ms}ms",
            extra=extra_data
        )

        return response

def register_fastapi_latency_middleware(app):
    """Registers FastAPILatencyMiddleware on the FastAPI application instance."""
    app.add_middleware(FastAPILatencyMiddleware)