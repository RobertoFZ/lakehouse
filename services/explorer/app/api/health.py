"""
Health check endpoints
"""

import time
from fastapi import APIRouter
from app.utils.health import (
    check_redis_health,
    get_comprehensive_health_status
)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """
    Comprehensive health check endpoint.

    Returns:
        Health status of the service and its dependencies
    """
    # Check Redis health
    redis_health = check_redis_health()
    
    # Get comprehensive health status
    return get_comprehensive_health_status(redis_health)


@router.get("/health/server")
async def server_health():
    """
    Server health check endpoint.
    """
    return {
        "status": "healthy",
        "service": "explorer",
        "timestamp": time.time()
    }


@router.get("/health/redis")
async def redis_health():
    """
    Redis health check endpoint.
    """
    return check_redis_health()
