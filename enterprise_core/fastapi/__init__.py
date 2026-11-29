"""
FastAPI Enterprise Core Integration Module.
Provides centralized error handling, latency middleware, and actuators for FastAPI.
"""
from enterprise_core.fastapi.error_handler import register_fastapi_error_handlers
from enterprise_core.fastapi.latency_middleware import (
    FastAPILatencyMiddleware,
    register_fastapi_latency_middleware,
)
from enterprise_core.fastapi.actuator_router import create_fastapi_actuators_router

__all__ = [
    "register_fastapi_error_handlers",
    "FastAPILatencyMiddleware",
    "register_fastapi_latency_middleware",
    "create_fastapi_actuators_router",
]