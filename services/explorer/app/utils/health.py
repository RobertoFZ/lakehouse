"""
Health check utilities for explorer service
"""

import time
from typing import Dict, Any
from app.clients.redis_client import redis_client


def check_redis_health() -> Dict[str, Any]:
    """
    Check Redis connectivity and health.
    
    Returns:
        Dictionary with Redis health status
    """
    try:
        # Test Redis connection using the existing client
        health_status = redis_client.health_check()
        
        if health_status:
            return {
                "status": "healthy",
                "details": {
                    "connection": "ok",
                    "service": "explorer",
                    "cache_ttl_status": 300,  # 5 minutes
                    "cache_ttl_results": 3600  # 1 hour
                }
            }
        else:
            return {
                "status": "unhealthy",
                "details": {
                    "connection": "failed",
                    "service": "explorer"
                }
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "details": {
                "connection": "failed",
                "error": str(e),
                "service": "explorer"
            }
        }


def get_comprehensive_health_status(
    redis_health: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Get comprehensive health status combining all service checks.
    
    Args:
        redis_health: Redis health status
        
    Returns:
        Dictionary with comprehensive health status
    """
    start_time = time.time()
    
    # Check overall status
    if redis_health["status"] == "healthy":
        overall_status = "healthy"
    else:
        overall_status = "degraded"
    
    response_time_ms = round((time.time() - start_time) * 1000, 2)
    
    return {
        "status": overall_status,
        "timestamp": time.time(),
        "response_time_ms": response_time_ms,
        "services": {
            "server": {
                "status": "healthy",
                "details": {
                    "service": "explorer",
                }
            },
            "redis": redis_health
        }
    } 