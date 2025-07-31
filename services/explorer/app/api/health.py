"""
Health check endpoints
"""

from fastapi import APIRouter
from app.clients.redis_client import redis_client

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns:
        Health status of the service and its dependencies
    """
    redis_healthy = redis_client.health_check()
    
    return {
        "status": "healthy" if redis_healthy else "degraded",
        "services": {
            "redis": "healthy" if redis_healthy else "unhealthy"
        }
    }
