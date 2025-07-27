"""
Catalog models
"""

from sqlalchemy import Column, Text, JSON, UniqueConstraint
from .base import BaseModel


class CatalogTable(BaseModel):
    """Catalog table metadata model."""
    
    __tablename__ = "tables"
    db = Column(Text, nullable=False)
    schema = Column(Text, nullable=False)
    name = Column(Text, nullable=False)
    columns = Column(JSON, nullable=False)
    tags = Column(JSON, nullable=False, default=dict)
    __table_args__ = (UniqueConstraint("db", "schema", "name", name="uq_tbl"),) 