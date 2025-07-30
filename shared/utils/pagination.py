"""
Shared pagination utilities
"""

from typing import TypeVar, Generic, List
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.orm import Session

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Common pagination parameters."""
    
    page: int = Field(
        1,
        ge=1,
        description="Page number (minimum 1)",
        error_messages={"ge": "Page number must be at least 1"}
    )
    page_size: int = Field(
        20,
        ge=1,
        le=1000,
        description="Items per page (1-1000)",
        error_messages={
            "ge": "Page size must be at least 1",
            "le": "Page size cannot exceed 1000"
        }
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response model."""
    
    items: List[T]
    page: int
    page_size: int
    total: int
    
    @property
    def total_pages(self) -> int:
        """Calculate total number of pages."""
        return (self.total + self.page_size - 1) // self.page_size
    
    @property
    def has_next(self) -> bool:
        """Check if there's a next page."""
        return self.page < self.total_pages
    
    @property
    def has_previous(self) -> bool:
        """Check if there's a previous page."""
        return self.page > 1


def get_total_count(session: Session, query: select) -> int:
    """
    Get total count for a query.
    
    Args:
        session: Database session
        query: SQLAlchemy select query
        
    Returns:
        Total count of records
    """
    count_query = select(func.count()).select_from(query.subquery())
    return session.execute(count_query).scalar_one()


def get_paginated_rows(
    session: Session, 
    query: select, 
    page: int, 
    page_size: int
) -> List:
    """
    Get paginated rows from a query.
    
    Args:
        session: Database session
        query: SQLAlchemy select query
        page: Page number (1-based)
        page_size: Number of items per page
        
    Returns:
        List of database objects
    """
    offset = (page - 1) * page_size
    return (
        session.execute(
            query.limit(page_size).offset(offset)
        )
        .scalars()
        .all()
    )


def paginate_query(
    session: Session,
    query: select,
    page: int = 1,
    page_size: int = 20
) -> tuple[List, int]:
    """
    Paginate a query and return results with total count.
    
    Args:
        session: Database session
        query: SQLAlchemy select query
        page: Page number (1-based)
        page_size: Number of items per page
        
    Returns:
        Tuple of (items, total_count)
    """
    total = get_total_count(session, query)
    items = get_paginated_rows(session, query, page, page_size)
    return items, total 