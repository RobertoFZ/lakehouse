"""
Redis client for caching query execution data
"""

import os
import logging
from typing import Any, Dict, Optional
from shared.utils import create_redis_service

logger = logging.getLogger(__name__)

# Cache TTL settings (in seconds)
STATUS_CACHE_TTL = int(os.getenv("STATUS_CACHE_TTL", "300"))  # 5 minutes
RESULTS_CACHE_TTL = int(os.getenv("RESULTS_CACHE_TTL", "3600"))  # 1 hour

# Create Redis service instance for explorer
redis_service = create_redis_service("explorer")


class RedisClient:
    """Redis client for caching query execution data."""

    def cache_execution_status(
        self, execution_id: str, status_data: Dict[str, Any]
    ) -> bool:
        """
        Cache execution status data.

        Args:
            execution_id: The execution ID
            status_data: Status data to cache

        Returns:
            True if successful, False otherwise
        """
        return redis_service.cache_data(
            "execution_status", execution_id, status_data, ttl=STATUS_CACHE_TTL
        )

    def get_cached_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """
        Get cached execution status.

        Args:
            execution_id: The execution ID

        Returns:
            Cached status data or None if not found
        """
        return redis_service.get_cached_data("execution_status", execution_id)

    def cache_execution_results(
        self,
        execution_id: str,
        results_data: Dict[str, Any],
        page_token: Optional[str] = None,
    ) -> bool:
        """
        Cache execution results data.

        Args:
            execution_id: The execution ID
            results_data: Results data to cache
            page_token: Pagination token for this result set

        Returns:
            True if successful, False otherwise
        """
        return redis_service.cache_data(
            "execution_results",
            execution_id,
            results_data,
            ttl=RESULTS_CACHE_TTL,
            page_token=page_token,
        )

    def get_cached_results(
        self, execution_id: str, page_token: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get cached execution results.

        Args:
            execution_id: The execution ID
            page_token: Pagination token for this result set

        Returns:
            Cached results data or None if not found
        """
        return redis_service.get_cached_data(
            "execution_results", execution_id, page_token=page_token
        )

    def invalidate_execution_cache(self, execution_id: str) -> bool:
        """
        Invalidate all cached data for an execution.

        Args:
            execution_id: The execution ID

        Returns:
            True if successful, False otherwise
        """
        # Invalidate status cache
        status_invalidated = redis_service.invalidate_cache(
            "execution_status", execution_id
        )

        # Invalidate all results cache for this execution
        results_invalidated = redis_service.invalidate_pattern(
            f"explorer:execution_results:{execution_id}:*"
        )

        return status_invalidated and results_invalidated

    def health_check(self) -> bool:
        """
        Check Redis connection health.

        Returns:
            True if Redis is healthy, False otherwise
        """
        return redis_service.health_check()


# Global Redis client instance
redis_client = RedisClient()
