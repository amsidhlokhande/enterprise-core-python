"""
Enterprise Core Python Library.
Shared foundation for Python microservices (supporting both Flask and FastAPI):
- Centralized Exception Taxonomy & Generic Error Envelope
- JSON Logging with Automatic PII Masking
- End-to-End Latency Tracking & Correlation Tracing
- Spring Boot-style Actuators (/health, /liveness, /readiness, /info, /metrics)
- OpenAPI 3.0 & Swagger UI Integration
"""

# Common foundation (framework-agnostic)
from enterprise_core.exception.base_exception import BaseEnterpriseException
from enterprise_core.logging.config import setup_enterprise_logging
from enterprise_core.logging.pii_filter import PIIMaskingFilter
from enterprise_core.logging.formatter import JsonLogFormatter

# Flask integrations
from enterprise_core.exception.error_handler import register_centralized_error_handlers
from enterprise_core.interceptor.latency_interceptor import register_latency_interceptors
from enterprise_core.actuator.actuator_routes import create_actuators_blueprint
from enterprise_core.swagger.swagger_routes import (
    create_swagger_blueprint,
    ACTUATOR_OPENAPI_PATHS,
)

# FastAPI integrations (conditionally imported or directly exposed)
try:
    from enterprise_core.fastapi.error_handler import register_fastapi_error_handlers
    from enterprise_core.fastapi.latency_middleware import (
        FastAPILatencyMiddleware,
        register_fastapi_latency_middleware,
    )
    from enterprise_core.fastapi.actuator_router import create_fastapi_actuators_router
    HAS_FASTAPI = True
except ImportError:
    HAS_FASTAPI = False

__all__ = [
    # Common
    "BaseEnterpriseException",
    "setup_enterprise_logging",
    "PIIMaskingFilter",
    "JsonLogFormatter",
    # Flask
    "register_centralized_error_handlers",
    "register_latency_interceptors",
    "create_actuators_blueprint",
    "create_swagger_blueprint",
    "ACTUATOR_OPENAPI_PATHS",
    # FastAPI
    "register_fastapi_error_handlers",
    "FastAPILatencyMiddleware",
    "register_fastapi_latency_middleware",
    "create_fastapi_actuators_router",
    "HAS_FASTAPI",
]

__version__ = "1.1.0"