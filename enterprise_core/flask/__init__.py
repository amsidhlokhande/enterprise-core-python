"""
Flask Enterprise Core Integration Module.
Provides centralized error handling, latency interceptors, actuators blueprint, and swagger blueprint.
"""
from enterprise_core.exception.error_handler import register_centralized_error_handlers
from enterprise_core.interceptor.latency_interceptor import register_latency_interceptors
from enterprise_core.actuator.actuator_routes import create_actuators_blueprint
from enterprise_core.swagger.swagger_routes import (
    create_swagger_blueprint,
    ACTUATOR_OPENAPI_PATHS,
)

__all__ = [
    "register_centralized_error_handlers",
    "register_latency_interceptors",
    "create_actuators_blueprint",
    "create_swagger_blueprint",
    "ACTUATOR_OPENAPI_PATHS",
]