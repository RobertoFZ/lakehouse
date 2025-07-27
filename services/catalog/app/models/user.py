"""
User model
"""

from sqlalchemy import Column, Text
from .base import BaseModel


class User(BaseModel):
    """User model."""
    
    __tablename__ = "users"
    email = Column(Text, unique=True, nullable=False) 