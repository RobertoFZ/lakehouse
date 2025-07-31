"""
Database fixtures for catalog service tests
"""

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.models.base import Base


@pytest.fixture(scope="session")
def engine():
    """Create in-memory SQLite engine for testing"""
    return create_engine("sqlite:///:memory:")


@pytest.fixture(scope="session")
def session_factory(engine):
    """Create session factory"""
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


@pytest.fixture
def session(session_factory):
    """Create database session with cleanup between tests"""
    session = session_factory()
    yield session
    session.execute(text("DELETE FROM tables"))
    session.commit()
    session.close()
