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


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(min=0.2, max=2),
    retry=retry_if_exception_type(httpx.HTTPError),
)
@breaker
async def validate_tables(tables: list[str]) -> dict:
    """
    Validate that tables exist in the catalog.

    Args:
        tables: List of fully qualified table names to validate

    Returns:
        Validation result with existing and non-existing tables
    """
    async with httpx.AsyncClient(timeout=5.0) as client:
        # Get all tables from catalog
        r = await client.get(
            f"{CATALOG_URL}/v1/catalog/tables", params={"page_size": 1000}
        )
        r.raise_for_status()
        catalog_data = r.json()

        # Build set of existing tables
        existing_tables = set()
        for item in catalog_data.get("items", []):
            table_name = f"{item['datasource']}.{item['db']}.{item['table']}"
            existing_tables.add(table_name)

        # Check which tables exist
        existing = []
        non_existing = []
        print(tables)
        for table in tables:
            if table in existing_tables:
                existing.append(table)
            else:
                non_existing.append(table)

        return {
            "existing": existing,
            "non_existing": non_existing,
            "valid": len(non_existing) == 0,
        }
