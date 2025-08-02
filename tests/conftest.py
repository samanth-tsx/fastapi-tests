"""
Pytest configuration and shared fixtures for the Book Management API tests.

This file ensures proper setup for all tests including async support.
"""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app
from app.repository import book_repository


@pytest.fixture(autouse=True)
def clear_repository():
    """Clear the repository before each test to ensure isolation."""
    book_repository.clear()
    yield
    book_repository.clear()


@pytest.fixture
def client() -> TestClient:
    """Provide a test client for the FastAPI application."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
async def async_client() -> AsyncClient:
    """Provide an async test client for the FastAPI application."""
    async with AsyncClient(app=app, base_url="http://test") as test_client:
        yield test_client 