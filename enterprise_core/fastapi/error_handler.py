"""
Centralized Error Handler for FastAPI Microservices.
Provides unified exception handling returning the standard enterprise error response template.
"""
import logging
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from enterprise_core.exception.base_exception import BaseEnterpriseException

logger = logging.getLogger(__name__)

def register_fastapi_error_handlers(
    app: FastAPI,
    default_internal_error_code: str = "ENTERPRISE_500",
    default_internal_error_msg: str = "An internal processing error occurred in the service."
):
    """
    Registers centralized exception handlers on the FastAPI application instance.
    Guarantees every error returns the common generic error response template.
    """

    @app.exception_handler(BaseEnterpriseException)
    async def enterprise_exception_handler(request: Request, exc: BaseEnterpriseException):
        correlation_id = getattr(request.state, "correlation_id", request.headers.get("X-Correlation-ID", "UNKNOWN"))
        path = request.url.path
        timestamp = datetime.now(timezone.utc).isoformat()

        logger.warning(
            f"Domain Exception [{exc.error_code}]: {exc.error_message} | Detail: {exc.error_detail_message}",
            extra={"correlation_id": correlation_id, "path": path, "status_code": exc.status_code}
        )

        payload = {
            "timestamp": timestamp,
            "status": exc.status_code,
            "errorCode": exc.error_code,
            "errorMessage": exc.error_message,
            "errorDetailMessage": exc.error_detail_message,
            "path": path,
            "correlationId": correlation_id,
            "details": exc.details
        }
        return JSONResponse(
            status_code=exc.status_code,
            content=payload,
            headers={"X-Correlation-ID": correlation_id}
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        correlation_id = getattr(request.state, "correlation_id", request.headers.get("X-Correlation-ID", "UNKNOWN"))
        path = request.url.path
        timestamp = datetime.now(timezone.utc).isoformat()
        details = [f"{'.'.join(str(loc) for loc in err.get('loc', []))}: {err.get('msg')}" for err in exc.errors()]

        logger.warning(
            f"Validation Exception: {len(details)} errors on path {path}",
            extra={"correlation_id": correlation_id, "path": path, "status_code": 400}
        )

        payload = {
            "timestamp": timestamp,
            "status": 400,
            "errorCode": "HTTP_400",
            "errorMessage": "Request validation failed",
            "errorDetailMessage": "Invalid request parameters or payload body.",
            "path": path,
            "correlationId": correlation_id,
            "details": details
        }
        return JSONResponse(
            status_code=400,
            content=payload,
            headers={"X-Correlation-ID": correlation_id}
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        correlation_id = getattr(request.state, "correlation_id", request.headers.get("X-Correlation-ID", "UNKNOWN"))
        path = request.url.path
        timestamp = datetime.now(timezone.utc).isoformat()

        logger.warning(
            f"HTTP Exception [{exc.status_code}]: {exc.detail}",
            extra={"correlation_id": correlation_id, "path": path, "status_code": exc.status_code}
        )

        payload = {
            "timestamp": timestamp,
            "status": exc.status_code,
            "errorCode": f"HTTP_{exc.status_code}",
            "errorMessage": str(exc.detail),
            "errorDetailMessage": f"HTTP error {exc.status_code}",
            "path": path,
            "correlationId": correlation_id,
            "details": [str(exc.detail)]
        }
        return JSONResponse(
            status_code=exc.status_code,
            content=payload,
            headers={"X-Correlation-ID": correlation_id}
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        correlation_id = getattr(request.state, "correlation_id", request.headers.get("X-Correlation-ID", "UNKNOWN"))
        path = request.url.path
        timestamp = datetime.now(timezone.utc).isoformat()

        logger.error(
            f"Unhandled Exception: {str(exc)}",
            exc_info=True,
            extra={"correlation_id": correlation_id, "path": path, "status_code": 500}
        )

        payload = {
            "timestamp": timestamp,
            "status": 500,
            "errorCode": default_internal_error_code,
            "errorMessage": default_internal_error_msg,
            "errorDetailMessage": f"Unhandled Exception type '{type(exc).__name__}': {str(exc)}",
            "path": path,
            "correlationId": correlation_id,
            "details": [str(exc)]
        }
        return JSONResponse(
            status_code=500,
            content=payload,
            headers={"X-Correlation-ID": correlation_id}
        )