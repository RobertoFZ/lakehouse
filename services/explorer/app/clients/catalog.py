"""
Catalog service client
"""

import os
import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
import pybreaker

CATALOG_URL = os.getenv("CATALOG_URL", "http://catalog:8001")
breaker = pybreaker.CircuitBreaker(fail_max=5, reset_timeout=30)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(min=0.2, max=2),
    retry=retry_if_exception_type(httpx.HTTPError),
)
@breaker
async def check_permissions(user_id: str, resources: list[str]) -> dict:
    """
    Check permissions for a user against a list of resources.

    Args:
        user_id: The user ID to check permissions for
        resources: List of resources to check access to

    Returns:
        Permission check result from catalog service
    """
    async with httpx.AsyncClient(timeout=5.0) as client:
        r = await client.post(
            f"{CATALOG_URL}/v1/permissions/check",
            json={"user_id": user_id, "action": "SELECT", "resources": resources},
        )
        r.raise_for_status()
        return r.json()
