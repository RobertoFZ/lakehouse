"""
Query execution utility functions
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import HTTPException
from app.utils.sql import (
    normalize_and_validate,
    extract_tables,
    convert_trino_to_athena_sql,
)
from app.clients.catalog import check_permissions, validate_tables
from app.clients.redis_client import redis_client
from app.core.executor import get_executor
from shared.utils.decorators import handle_http_errors, log_operation

logger = logging.getLogger(__name__)
EXEC = get_executor()


@handle_http_errors("sql_validation_error", "SQL validation")
def validate_sql_query(sql: str, datasource: str, database: str) -> List[str]:
    """
    Validate SQL query and extract table resources.

    Args:
        sql: SQL query to validate (Trino format)
        datasource: Data source name
        database: Database name

    Returns:
        List of table resources extracted from the query

    Raises:
        HTTPException: If SQL validation fails
    """
    # Use Trino dialect for validation and table extraction
    sql_norm = normalize_and_validate(sql, dialect="trino")
    resources = extract_tables(sql_norm, datasource, database)
    return resources


@handle_http_errors("validation_error", "table validation")
@log_operation("table validation")
async def validate_table_resources(resources: List[str]) -> None:
    """
    Validate that all table resources exist in the catalog.

    Args:
        resources: List of table resources to validate

    Raises:
        HTTPException: If any tables don't exist
    """
    validation_result = await validate_tables(resources)
    if not validation_result["valid"]:
        logger.error(
            f"Table validation failed: "
            f"{len(validation_result['non_existing'])} tables don't exist"
        )
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Invalid tables found",
                "message": ("One or more tables do not exist in the catalog"),
                "type": "table_validation_error",
                "non_existing_tables": validation_result["non_existing"],
                "total_tables_checked": len(resources),
                "invalid_tables_count": len(validation_result["non_existing"]),
                "help": (
                    "Verify that all tables exist in the specified "
                    "datasource and database"
                ),
            },
        )


@handle_http_errors("permission_error", "permission check")
@log_operation("permission check")
async def check_user_permissions(user_id: str, resources: List[str]) -> None:
    """
    Check if user has permission to access the table resources.

    Args:
        user_id: User ID to check permissions for
        resources: List of table resources to check

    Raises:
        HTTPException: If user doesn't have permission
    """
    data = await check_permissions(user_id, resources)
    if data.get("decision") != "ALLOW":
        logger.error(
            f"Permission denied for user {user_id}: "
            f"{len(data.get('denied', []))} tables denied"
        )
        raise HTTPException(
            status_code=403,
            detail={
                "error": "Permission denied",
                "message": (
                    "You don't have permission to access the requested tables"
                ),
                "type": "permission_error",
                "denied_tables": data.get("denied", []),
                "total_tables": len(resources),
                "denied_count": len(data.get("denied", [])),
                "effective_roles": data.get("effective_roles", []),
                "help": (
                    "Contact your administrator to request access to "
                    "these tables"
                ),
            },
        )


@handle_http_errors("execution_error", "query execution")
@log_operation("query execution")
def submit_query_execution(
    sql: str, default_catalog: str = None, default_schema: str = None
) -> Dict[str, Any]:
    """
    Submit a query for execution.

    Args:
        sql: SQL query to execute (Trino or normal SQL)
        default_catalog: Default catalog for unqualified tables
        default_schema: Default schema for unqualified tables

    Returns:
        Dictionary with execution details

    Raises:
        HTTPException: If query execution fails
    """
    # Detect SQL format and convert if needed
    from app.utils.sql import detect_sql_format
    
    sql_format = detect_sql_format(sql)
    
    # Always convert to Athena-compatible SQL
    # This handles both Trino format (catalog.schema.table) and normal SQL
    # (table) by converting unqualified table names to use default database
    athena_sql = convert_trino_to_athena_sql(
        sql, default_catalog, default_schema
    )
    
    execution_id = EXEC.start(athena_sql)
    logger.info(f"Query execution started: {execution_id}")
    
    return {
        "execution_id": execution_id,
        "status": "RUNNING",
        "original_sql": sql,
        "athena_sql": athena_sql,
        "sql_format": sql_format,
        "executor_type": "athena",
    }


@handle_http_errors("status_error", "status check")
@log_operation("status check")
def get_query_status(execution_id: str) -> Dict[str, Any]:
    """
    Get the status of a query execution with Redis caching.

    Args:
        execution_id: The execution ID to check

    Returns:
        Dictionary with execution status and metrics

    Raises:
        HTTPException: If execution ID is not found or status check fails
    """
    # Try to get cached status first
    cached_status = redis_client.get_cached_status(execution_id)
    if cached_status:
        logger.info(f"Returning cached status for execution {execution_id}")
        return cached_status

    # If not cached, get from executor and cache the result
    st = EXEC.status(execution_id)
    status_data = {
        "status": st.status,
        "state_change_reason": st.state_change_reason,
        "bytes_scanned": st.bytes_scanned,
        "duration_ms": st.duration_ms,
        "cost_usd": st.cost_usd,
    }

    # Cache the status data
    redis_client.cache_execution_status(execution_id, status_data)
    logger.info(f"Cached status for execution {execution_id}")

    return status_data


@handle_http_errors("results_error", "results retrieval")
@log_operation("results retrieval")
def get_query_results(
    execution_id: str, next_token: Optional[str] = None, page_size: int = 1000
) -> Dict[str, Any]:
    """
    Get the results of a completed query execution with Redis caching.

    Args:
        execution_id: The execution ID to get results for
        next_token: Pagination token for next page
        page_size: Number of rows to return per page

    Returns:
        Query results with columns, rows, and pagination info

    Raises:
        HTTPException: If execution ID is not found or results retrieval fails
    """
    # Try to get cached results first
    cached_results = redis_client.get_cached_results(execution_id, next_token)
    if cached_results:
        logger.info(
            f"Returning cached results for execution {execution_id} "
            f"(page: {next_token})"
        )
        return cached_results

    # If not cached, get from executor and cache the result
    cols, rows, nt = EXEC.results(execution_id, next_token, page_size)
    results_data = {
        "columns": cols,
        "rows": rows,
        "next_token": nt,
    }

    # Cache the results data
    redis_client.cache_execution_results(
        execution_id, results_data, next_token
    )
    logger.info(
        f"Cached results for execution {execution_id} "
        f"(page: {next_token})"
    )

    return results_data


@log_operation("query submission")
async def process_query_submission(
    sql: str, datasource: str, database: str, user_id: str
) -> Dict[str, Any]:
    """
    Complete query submission process with all validations.

    Args:
        sql: Trino SQL query to execute
        datasource: Data source name
        database: Database name
        user_id: User ID submitting the query

    Returns:
        Dictionary with execution details

    Raises:
        HTTPException: If any validation or execution step fails
    """
    resources = validate_sql_query(sql, datasource, database)

    await validate_table_resources(resources)
    await check_user_permissions(user_id, resources)

    return submit_query_execution(sql, datasource, database)
