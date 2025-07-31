"""
Health API
"""

import time
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.utils.health import (
    check_database_health,
    check_redis_health,
    get_comprehensive_health_status,
)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Comprehensive health check endpoint.

    Returns:
        Health status of the service and its dependencies
    """
    # Check database health
    db_health = check_database_health(db)

    # Check Redis health
    redis_health = check_redis_health()

    # Get comprehensive health status
    return get_comprehensive_health_status(db_health, redis_health)


@router.get("/health/server")
async def server_health():
    """
    Server health check endpoint.
    """
    return {
        "status": "healthy",
        "service": "catalog",
        "timestamp": time.time()
    }


@router.get("/health/database")
async def database_health(db: Session = Depends(get_db)):
    """
    Database health check endpoint.
    """
    return check_database_health(db)


@router.get("/health/redis")
async def redis_health():
    """
    Redis health check endpoint.
    """
    return check_redis_health()
