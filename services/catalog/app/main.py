"""
Catalog & Permissions service
"""

from fastapi import FastAPI
from app.api.health import router as health_router
from app.api.v1.permissions import router as permissions_router
from app.api.v1.catalog import router as catalog_router

app = FastAPI(title="Catalog & Permissions", version="0.1.0")

# Include routers
app.include_router(health_router)
app.include_router(permissions_router)
app.include_router(catalog_router)
