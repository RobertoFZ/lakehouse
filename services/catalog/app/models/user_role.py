"""
UserRole model
"""

from sqlalchemy import Column, String, ForeignKey
from .base import BaseModel


class UserRole(BaseModel):
    """User-Role association model."""
    
    __tablename__ = "user_roles"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    role_id = Column(String, ForeignKey("roles.id"), primary_key=True) 