"""
Permission model
"""

from sqlalchemy import Column, String, Text, ForeignKey
from .base import BaseModel


class Permission(BaseModel):
    """Permission model."""
    
    __tablename__ = "permissions"
    role_id = Column(String, ForeignKey("roles.id"), nullable=False)
    action = Column(String(16), nullable=False)  # 'SELECT'
    resource_pattern = Column(Text, nullable=False) 