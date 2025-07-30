"""
Catalog API
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.catalog import CatalogTablesResponse
from app.utils.catalog import get_catalog_tables

router = APIRouter(prefix="/v1/catalog", tags=["catalog"])


@router.get("/tables", response_model=CatalogTablesResponse)
def list_tables(
    datasource: str | None = Query(None, description="Filter by datasource"),
    db: str | None = Query(None, description="Filter by database"),
    search: str | None = Query(None, description="Search by table name"),
    page: int = Query(1, ge=1, description="Page number (minimum 1)"),
    page_size: int = Query(20, ge=1, le=1000, description="Items per page (1-1000)"),
    session: Session = Depends(get_db),
) -> CatalogTablesResponse:
    """
    List tables in the catalog with filtering and pagination.

    Args:
        datasource: Filter by datasource name
        db: Filter by database name
        search: Search by table name (case-insensitive)
        page: Page number (minimum 1)
        page_size: Number of items per page (1-1000)
        session: Database session (injected by FastAPI)

    Returns:
        CatalogTablesResponse: Paginated list of tables with metadata

    Raises:
        HTTPException: If database errors occur
    """
    return get_catalog_tables(
        session=session,
        datasource=datasource,
        db=db,
        search=search,
        page=page,
        page_size=page_size,
    )
