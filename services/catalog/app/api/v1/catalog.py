"""
Catalog API
"""

from fastapi import APIRouter
from sqlalchemy import select, func
from app.config.database import SessionLocal
from app.models import CatalogTable

router = APIRouter(prefix="/v1/catalog", tags=["catalog"])


@router.get("/tables")
def list_tables(
    datasource: str | None = None,
    db: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    """
    List tables in the catalog.

    Args:
        db: Filter by database.
        schema: Filter by schema.
        search: Search by table name.
        page: Page number.
    """
    with SessionLocal() as s:
        q = select(CatalogTable)
        if datasource:
            q = q.where(CatalogTable.datasource == datasource)
        if db:
            q = q.where(CatalogTable.db == db)
        if search:
            q = q.where(CatalogTable.name.ilike(f"%{search}%"))
        total = s.execute(select(func.count()).select_from(q.subquery())).scalar_one()
        rows = (
            s.execute(q.limit(page_size).offset((page - 1) * page_size)).scalars().all()
        )
        items = [
            {
                "datasource": t.datasource,
                "db": t.db,
                "table": t.name,
                "columns": t.columns,
            }
            for t in rows
        ]
        return {"items": items, "page": page, "total": total}
