"""
Health check utilities for catalog service
"""

import time
from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from shared.utils import create_redis_service

# Create Redis service for catalog
redis_service = create_redis_service("catalog")


def check_database_health(session: Session) -> Dict[str, Any]:
    """
    Check database connectivity and health.
    
    Args:
        session: Database session
        
    Returns:
        Dictionary with database health status
    """
    try:
        # Test database connection with a simple query
        result = session.execute(text("SELECT 1"))
        result.fetchone()
        
        # Test if we can access the catalog tables
        result = session.execute(text("SELECT COUNT(*) FROM tables"))
        table_count = result.scalar()
        
        return {
            "status": "healthy",
            "details": {
                "connection": "ok",
                "tables_count": table_count,
                "response_time_ms": 0  # Could be enhanced with timing
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "details": {
                "connection": "failed",
                "error": str(e)
            }
        }


def check_redis_health() -> Dict[str, Any]:
    """
    Check Redis connectivity and health.
    
    Returns:
        Dictionary with Redis health status
    """
    try:
        # Test Redis connection
        health_status = redis_service.health_check()
        
        if health_status:
            return {
                "status": "healthy",
                "details": {
                    "connection": "ok",
                    "service": "catalog"
                }
            }
        else:
            return {
                "status": "unhealthy",
                "details": {
                    "connection": "failed",
                    "service": "catalog"
                }
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "details": {
                "connection": "failed",
                "error": str(e),
                "service": "catalog"
            }
        }


def get_comprehensive_health_status(
    db_health: Dict[str, Any], redis_health: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Get comprehensive health status combining all service checks.
    
    Args:
        db_health: Database health status
        redis_health: Redis health status
        
    Returns:
        Dictionary with comprehensive health status
    """
    start_time = time.time()
    
    # Determine overall status
    all_healthy = (
        db_health["status"] == "healthy" and 
        redis_health["status"] == "healthy"
    )
    
    overall_status = "healthy" if all_healthy else "degraded"
    
    response_time_ms = round((time.time() - start_time) * 1000, 2)
    
    return {
        "status": overall_status,
        "timestamp": time.time(),
        "response_time_ms": response_time_ms,
        "services": {
            "server": {
                "status": "healthy",
                "details": {
                    "service": "catalog",
                }
            },
            "database": db_health,
            "redis": redis_health
        }
    } 