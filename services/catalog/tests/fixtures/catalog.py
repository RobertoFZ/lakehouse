"""
Fixtures for catalog endpoint tests
"""

import pytest
from unittest.mock import Mock
from faker import Faker
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app

fake = Faker()


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
def mock_db_session():
    """Mock database session fixture"""
    return Mock(spec=Session)


@pytest.fixture
def sample_catalog_table():
    """Generate a sample catalog table data"""
    return {
        "datasource": fake.word(),
        "db": fake.word(),
        "name": fake.word(),
        "columns": [
            {"name": fake.word(), "type": "string"},
            {"name": fake.word(), "type": "integer"},
            {"name": fake.word(), "type": "timestamp"},
        ],
    }


@pytest.fixture
def sample_catalog_tables():
    """Generate multiple sample catalog table data"""
    tables = []
    for _ in range(5):
        tables.append(
            {
                "datasource": fake.word(),
                "db": fake.word(),
                "name": fake.word(),
                "columns": [
                    {"name": fake.word(), "type": "string"},
                    {"name": fake.word(), "type": "integer"},
                ],
            }
        )
    return tables


@pytest.fixture
def mock_catalog_response():
    """Mock catalog response fixture"""
    return {
        "items": [
            {
                "datasource": "test_datasource",
                "db": "test_db",
                "table": "test_table",
                "columns": [
                    {"name": "id", "type": "integer"},
                    {"name": "name", "type": "string"},
                ],
            }
        ],
        "page": 1,
        "total": 1,
    }
