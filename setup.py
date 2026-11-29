"""
Setup script for enterprise-core-python.
Enables standard pip install -e . and wheel packaging with centralized dependency versions.
Supports both Flask and FastAPI enterprise microservices.
"""
from setuptools import setup, find_packages

setup(
    name="enterprise-core-python",
    version="1.1.0",
    packages=find_packages(include=["enterprise_core", "enterprise_core.*"]),
    install_requires=[
        "python-json-logger==2.0.7",
        "requests==2.32.3",
        "urllib3==2.2.3",
        "pytest==8.3.3",
    ],
    extras_require={
        "flask": [
            "Flask==3.1.0",
            "werkzeug==3.1.3",
            "gunicorn==23.0.0",
            "waitress==3.0.1",
        ],
        "fastapi": [
            "fastapi>=0.115.0",
            "uvicorn>=0.30.0",
            "pydantic>=2.8.0",
            "httpx>=0.27.0",
        ],
        "all": [
            "Flask==3.1.0",
            "werkzeug==3.1.3",
            "gunicorn==23.0.0",
            "waitress==3.0.1",
            "fastapi>=0.115.0",
            "uvicorn>=0.30.0",
            "pydantic>=2.8.0",
            "httpx>=0.27.0",
        ],
    },
    python_requires=">=3.10",
)