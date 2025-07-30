"""
Catalog models
"""

from sqlalchemy import Column, Text, JSON, UniqueConstraint
from .base import BaseModel


class CatalogTable(BaseModel):
    """Catalog table metadata model."""

    __tablename__ = "tables"
    datasource = Column(Text, nullable=False)
    db = Column(Text, nullable=False)
    name = Column(Text, nullable=False)
    columns = Column(JSON, nullable=False)
    __table_args__ = (UniqueConstraint("datasource", "db", "name", name="uq_tbl"),)
