"""
Query schemas
"""

from pydantic import BaseModel


class QueryIn(BaseModel):
    """Input schema for query requests."""
    
    sql: str
    default_catalog: str | None = None
    default_schema: str | None = None
    page_size: int | None = 1000 