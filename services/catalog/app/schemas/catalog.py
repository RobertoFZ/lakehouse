"""
Catalog schemas
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field


class TableColumn(BaseModel):
    """Schema for table column information."""

    name: str = Field(..., description="Column name")
    type: str = Field(..., description="Column data type")


class CatalogTableOut(BaseModel):
    """Output schema for catalog table information."""

    datasource: str = Field(..., description="Data source name")
    db: str = Field(..., description="Database name")
    table: str = Field(..., description="Table name")
    columns: List[Dict[str, Any]] = Field(..., description="Table columns")


class CatalogTablesResponse(BaseModel):
    """Response schema for catalog tables list."""

    items: List[CatalogTableOut] = Field(..., description="List of tables")
    page: int = Field(..., description="Current page number")
    total: int = Field(..., description="Total number of tables")


class CatalogTablesQuery(BaseModel):
    """Query parameters for catalog tables endpoint."""

    datasource: Optional[str] = Field(None, description="Filter by datasource")
    db: Optional[str] = Field(None, description="Filter by database")
    search: Optional[str] = Field(None, description="Search by table name")
    page: int = Field(
        1,
        ge=1,
        description="Page number (minimum 1)",
        error_messages={"ge": "Page number must be at least 1"},
    )
    page_size: int = Field(
        20,
        ge=1,
        le=1000,
        description="Items per page (1-1000)",
        error_messages={
            "ge": "Page size must be at least 1",
            "le": "Page size cannot exceed 1000",
        },
    )
