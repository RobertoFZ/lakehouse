"""
Base models and utilities
"""

import uuid
from sqlalchemy import Column, String
from app.config.database import Base


def _uuid():
    """Generate a UUID string for primary keys."""
    return str(uuid.uuid4())


class BaseModel(Base):
    """Base model with common fields."""
    
    __abstract__ = True
    id = Column(String, primary_key=True, default=_uuid) 