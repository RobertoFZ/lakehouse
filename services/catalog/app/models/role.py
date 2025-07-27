"""
Role model
"""

from sqlalchemy import Column, Text
from .base import BaseModel


class Role(BaseModel):
    """Role model."""
    
    __tablename__ = "roles"
    name = Column(Text, unique=True, nullable=False) 