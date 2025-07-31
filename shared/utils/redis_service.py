"""
Reusable Redis service for caching across services
"""

import os
import json
import logging
from typing import Any, Dict, Optional
from redis import Redis, ConnectionError, TimeoutError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
import pybreaker

logger = logging.getLogger(__name__)

# Redis configuration
REDIS_HOST = os.getenv("REDIS_HOST", "redis")  # Default to 'redis' for Docker
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_SSL = os.getenv("REDIS_SSL", "false").lower() == "true"

# Default cache TTL settings (in seconds)
DEFAULT_CACHE_TTL = int(os.getenv("DEFAULT_CACHE_TTL", "300"))  # 5 minutes

# Circuit breaker for Redis operations
redis_breaker = pybreaker.CircuitBreaker(fail_max=5, reset_timeout=30)


class RedisService:
    """Reusable Redis service for caching across services."""

    def __init__(self, service_name: str = "default"):
        """
        Initialize Redis service.

        Args:
            service_name: Name of the service using this Redis instance
        """
        self.service_name = service_name
        self.redis = Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            db=REDIS_DB,
            password=REDIS_PASSWORD,
            ssl=REDIS_SSL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

    def _get_key(self, key_type: str, identifier: str, **kwargs) -> str:
        """
        Generate Redis key with service prefix.

        Args:
            key_type: Type of data being cached
            identifier: Primary identifier
            **kwargs: Additional key components

        Returns:
            Redis key string
        """
        key_parts = [self.service_name, key_type, identifier]
        for k, v in sorted(kwargs.items()):
            if v is not None:
                key_parts.append(f"{k}:{v}")
        return ":".join(key_parts)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=0.1, max=1),
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
    )
    @redis_breaker
    def cache_data(
        self,
        key_type: str,
        identifier: str,
        data: Dict[str, Any],
        ttl: int = DEFAULT_CACHE_TTL,
        **kwargs,
    ) -> bool:
        """
        Cache data with service-specific key.

        Args:
            key_type: Type of data being cached
            identifier: Primary identifier
            data: Data to cache
            ttl: Time to live in seconds
            **kwargs: Additional key components

        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._get_key(key_type, identifier, **kwargs)
            self.redis.setex(key, ttl, json.dumps(data))
            logger.debug(
                f"Cached {key_type} for {identifier} " f"in service {self.service_name}"
            )
            return True
        except Exception as e:
            logger.error(
                f"Failed to cache {key_type} for {identifier} "
                f"in service {self.service_name}: {e}"
            )
            return False

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=0.1, max=1),
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
    )
    @redis_breaker
    def get_cached_data(
        self, key_type: str, identifier: str, **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        Get cached data with service-specific key.

        Args:
            key_type: Type of data being cached
            identifier: Primary identifier
            **kwargs: Additional key components

        Returns:
            Cached data or None if not found
        """
        try:
            key = self._get_key(key_type, identifier, **kwargs)
            data = self.redis.get(key)
            if data:
                logger.debug(
                    f"Cache hit for {key_type} {identifier} "
                    f"in service {self.service_name}"
                )
                return json.loads(data)
            logger.debug(
                f"Cache miss for {key_type} {identifier} "
                f"in service {self.service_name}"
            )
            return None
        except Exception as e:
            logger.error(
                f"Failed to get cached {key_type} for {identifier} "
                f"in service {self.service_name}: {e}"
            )
            return None

    def invalidate_cache(self, key_type: str, identifier: str, **kwargs) -> bool:
        """
        Invalidate cached data.

        Args:
            key_type: Type of data being cached
            identifier: Primary identifier
            **kwargs: Additional key components

        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._get_key(key_type, identifier, **kwargs)
            self.redis.delete(key)
            logger.debug(
                f"Invalidated cache for {key_type} {identifier} "
                f"in service {self.service_name}"
            )
            return True
        except Exception as e:
            logger.error(
                f"Failed to invalidate cache for {key_type} {identifier} "
                f"in service {self.service_name}: {e}"
            )
            return False

    def invalidate_pattern(self, pattern: str) -> bool:
        """
        Invalidate all cached data matching a pattern.

        Args:
            pattern: Redis pattern to match

        Returns:
            True if successful, False otherwise
        """
        try:
            keys = self.redis.keys(pattern)
            if keys:
                self.redis.delete(*keys)
                logger.debug(
                    f"Invalidated {len(keys)} keys matching pattern "
                    f"'{pattern}' in service {self.service_name}"
                )
            return True
        except Exception as e:
            logger.error(
                f"Failed to invalidate pattern '{pattern}' "
                f"in service {self.service_name}: {e}"
            )
            return False

    def health_check(self) -> bool:
        """
        Check Redis connection health.

        Returns:
            True if Redis is healthy, False otherwise
        """
        try:
            self.redis.ping()
            return True
        except Exception as e:
            logger.error(
                f"Redis health check failed for service " f"{self.service_name}: {e}"
            )
            return False


def create_redis_service(service_name: str) -> RedisService:
    """
    Create a Redis service instance for a specific service.

    Args:
        service_name: Name of the service

    Returns:
        RedisService instance
    """
    return RedisService(service_name)
