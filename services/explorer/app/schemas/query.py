"""
Query schemas
"""

from pydantic import BaseModel


class QueryIn(BaseModel):
    """Input schema for query requests."""

    sql: str
    datasource: str | None = None
    database: str | None = None
    page_size: int | None = 1000
