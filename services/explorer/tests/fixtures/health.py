"""
Fixtures for health endpoint tests
"""

import pytest
from unittest.mock import Mock
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
def mock_redis_service():
    """Mock Redis service fixture"""
    mock_service = Mock()
    mock_service.health_check.return_value = True
    return mock_service
