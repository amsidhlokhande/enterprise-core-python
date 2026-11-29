"""
Enterprise Spring Boot-Style Actuators and Operational Health Probes for FastAPI.
Mounted strictly under the service context path using APIRouter.
"""
import time
import sys
from datetime import datetime, timezone
from typing import Callable, Optional, Dict, Any, Tuple
from fastapi import APIRouter
from fastapi.responses import JSONResponse

def create_fastapi_actuators_router(
    context_path: str,
    service_name: str,
    version: str = "1.0.0",
    health_callback: Optional[Callable[[], Tuple[bool, Dict[str, Any]]]] = None,
    readiness_callback: Optional[Callable[[], Tuple[bool, Optional[str]]]] = None
) -> APIRouter:
    """
    Factory function creating an enterprise actuators APIRouter mounted under context_path.
    
    Endpoints provided:
    - GET {context_path}/health
    - GET {context_path}/health/liveness
    - GET {context_path}/health/readiness
    - GET {context_path}/info
    - GET {context_path}/metrics
    """
    router = APIRouter(prefix=context_path, tags=["Actuators"])
    start_time = time.time()

    @router.get("/health", summary="Overall system health and component status")
    async def health():
        components = {"diskSpace": {"status": "UP"}}
        is_healthy = True

        if health_callback:
            try:
                cb_healthy, custom_components = health_callback()
                is_healthy = cb_healthy
                components.update(custom_components)
            except Exception as ex:
                is_healthy = False
                components["customCheck"] = {"status": "DOWN", "error": str(ex)}

        payload = {
            "status": "UP" if is_healthy else "DEGRADED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "contextPath": context_path,
            "components": components
        }
        return JSONResponse(status_code=200 if is_healthy else 503, content=payload)

    @router.get("/health/liveness", summary="Kubernetes / Cloud Run liveness probe")
    async def liveness():
        return {"status": "UP", "probe": "liveness"}

    @router.get("/health/readiness", summary="Kubernetes / Cloud Run readiness probe")
    async def readiness():
        is_ready = True
        reason = None

        if readiness_callback:
            try:
                is_ready, reason = readiness_callback()
            except Exception as ex:
                is_ready = False
                reason = str(ex)

        if is_ready:
            return {"status": "UP", "probe": "readiness"}
        
        payload = {"status": "OUT_OF_SERVICE", "probe": "readiness"}
        if reason:
            payload["reason"] = reason
        return JSONResponse(status_code=503, content=payload)

    @router.get("/info", summary="Application metadata and runtime information")
    async def info():
        return {
            "app": {
                "name": service_name,
                "version": version,
                "contextPath": context_path
            },
            "python": {
                "version": sys.version,
                "runtime": f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
            },
            "uptimeSeconds": round(time.time() - start_time, 2)
        }

    @router.get("/metrics", summary="Basic operational metrics")
    async def metrics():
        return {
            "uptimeSeconds": round(time.time() - start_time, 2),
            "status": "UP",
            "service": service_name
        }

    return router