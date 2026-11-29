"""
Unit tests for FastAPI enterprise_core features:
- Exception handling (domain, HTTP, validation, generic)
- Latency & correlation-ID middleware
- Spring Boot-style Actuators
"""
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from enterprise_core import (
    BaseEnterpriseException,
    register_fastapi_error_handlers,
    register_fastapi_latency_middleware,
    create_fastapi_actuators_router,
)

class SampleDomainException(BaseEnterpriseException):
    def __init__(self):
        super().__init__(
            error_code="TEST_404",
            error_message="Resource not found.",
            error_detail_message="The entity with id 123 does not exist.",
            status_code=404,
            details=["Ensure correct ID is supplied."]
        )

@pytest.fixture
def fastapi_app():
    app = FastAPI(title="Test FastAPI Microservice")
    register_fastapi_latency_middleware(app)
    register_fastapi_error_handlers(app, default_internal_error_code="APP_500")

    actuator_router = create_fastapi_actuators_router(
        context_path="/test-service",
        service_name="test-fastapi-service",
        version="1.0.0"
    )
    app.include_router(actuator_router)

    @app.get("/test-service/success")
    async def get_success():
        return {"status": "ok"}

    @app.get("/test-service/domain-error")
    async def get_domain_error():
        raise SampleDomainException()

    @app.get("/test-service/http-error")
    async def get_http_error():
        raise HTTPException(status_code=403, detail="Forbidden action")

    @app.get("/test-service/unhandled-error")
    async def get_unhandled_error():
        raise ValueError("Unexpected calculation crash")

    return app

def test_fastapi_latency_and_correlation(fastapi_app):
    client = TestClient(fastapi_app)
    resp = client.get("/test-service/success", headers={"X-Correlation-ID": "test-cid-12345"})
    assert resp.status_code == 200
    assert resp.headers.get("X-Correlation-ID") == "test-cid-12345"
    assert "X-Response-Time-Ms" in resp.headers

def test_fastapi_domain_exception(fastapi_app):
    client = TestClient(fastapi_app)
    resp = client.get("/test-service/domain-error")
    assert resp.status_code == 404
    data = resp.json()
    assert data["errorCode"] == "TEST_404"
    assert data["errorMessage"] == "Resource not found."
    assert "The entity with id 123" in data["errorDetailMessage"]

def test_fastapi_http_exception(fastapi_app):
    client = TestClient(fastapi_app)
    resp = client.get("/test-service/http-error")
    assert resp.status_code == 403
    data = resp.json()
    assert data["errorCode"] == "HTTP_403"
    assert data["errorMessage"] == "Forbidden action"

def test_fastapi_unhandled_exception(fastapi_app):
    client = TestClient(fastapi_app, raise_server_exceptions=False)
    resp = client.get("/test-service/unhandled-error")
    assert resp.status_code == 500
    data = resp.json()
    assert data["errorCode"] == "APP_500"
    assert "ValueError" in data["errorDetailMessage"]

def test_fastapi_actuators(fastapi_app):
    client = TestClient(fastapi_app)
    h_resp = client.get("/test-service/health")
    assert h_resp.status_code == 200
    assert h_resp.json()["status"] == "UP"

    live_resp = client.get("/test-service/health/liveness")
    assert live_resp.status_code == 200
    assert live_resp.json()["probe"] == "liveness"

    ready_resp = client.get("/test-service/health/readiness")
    assert ready_resp.status_code == 200

    info_resp = client.get("/test-service/info")
    assert info_resp.status_code == 200
    assert info_resp.json()["app"]["name"] == "test-fastapi-service"