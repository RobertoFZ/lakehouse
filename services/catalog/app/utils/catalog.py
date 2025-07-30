"""
Catalog utility functions
"""

import logging
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models import CatalogTable
from app.schemas.catalog import CatalogTableOut, CatalogTablesResponse
from shared.utils.decorators import handle_http_errors, log_operation

logger = logging.getLogger(__name__)


def build_catalog_query(
    datasource: Optional[str] = None,
    db: Optional[str] = None,
    search: Optional[str] = None,
) -> select:
    """
    Build SQLAlchemy query for catalog tables with filters.

    Args:
        datasource: Filter by datasource name
        db: Filter by database name
        search: Search by table name (case-insensitive)

    Returns:
        SQLAlchemy select query with applied filters
    """
    q = select(CatalogTable)

    if datasource:
        q = q.where(CatalogTable.datasource == datasource)
    if db:
        q = q.where(CatalogTable.db == db)
    if search:
        q = q.where(CatalogTable.name.ilike(f"%{search}%"))

    return q


def convert_rows_to_response(rows) -> list[CatalogTableOut]:
    """
    Convert database rows to response format.

    Args:
        rows: List of CatalogTable database objects

    Returns:
        List of CatalogTableOut objects
    """
    return [
        CatalogTableOut(
            datasource=t.datasource,
            db=t.db,
            table=t.name,
            columns=t.columns,
        )
        for t in rows
    ]


def get_total_count(session: Session, query: select) -> int:
    """
    Get total count for a query.

    Args:
        session: Database session
        query: SQLAlchemy select query

    Returns:
        Total count of records
    """
    return session.execute(
        select(func.count()).select_from(query.subquery())
    ).scalar_one()


def get_paginated_rows(
    session: Session, query: select, page: int, page_size: int
):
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
    return (
        session.execute(
            query.limit(page_size).offset((page - 1) * page_size)
        )
        .scalars()
        .all()
    )


@handle_http_errors("database_error", "catalog tables retrieval")
@log_operation("catalog tables retrieval")
def get_catalog_tables(
    session: Session,
    datasource: Optional[str] = None,
    db: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> CatalogTablesResponse:
    """
    Get catalog tables with filtering and pagination.
    
    Args:
        session: Database session
        datasource: Filter by datasource name
        db: Filter by database name
        search: Search by table name (case-insensitive)
        page: Page number (minimum 1)
        page_size: Number of items per page (1-1000)
        
    Returns:
        CatalogTablesResponse: Paginated list of tables with metadata
        
    Raises:
        HTTPException: If database error occurs
    """
    # Build query with filters
    q = build_catalog_query(datasource, db, search)
    
    # Get total count
    total = get_total_count(session, q)
    
    # Get paginated results
    rows = get_paginated_rows(session, q, page, page_size)
    
    # Convert to response format
    items = convert_rows_to_response(rows)
    
    logger.info(
        f"Retrieved {len(items)} tables from catalog "
        f"(page {page}, total: {total})"
    )
    
    return CatalogTablesResponse(
        items=items,
        page=page,
        total=total,
    )
