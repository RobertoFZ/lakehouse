"""
Query execution utility functions
"""

import logging
from typing import List, Dict, Any
from fastapi import HTTPException
from app.utils.sql import (
    normalize_and_validate,
    extract_tables,
)
from app.clients.catalog import check_permissions, validate_tables
from app.core.executor import get_executor
from shared.utils.decorators import handle_http_errors, log_operation

logger = logging.getLogger(__name__)
EXEC = get_executor()


@handle_http_errors("sql_validation_error", "SQL validation")
def validate_sql_query(sql: str, datasource: str, database: str) -> List[str]:
    """
    Validate SQL query and extract table resources.

    Args:
        sql: SQL query to validate
        datasource: Data source name
        database: Database name

    Returns:
        List of table resources extracted from the query

    Raises:
        HTTPException: If SQL validation fails
    """
    sql_norm = normalize_and_validate(sql)
    resources = extract_tables(sql_norm, datasource, database)
    logger.info(
        f"SQL validation successful, extracted {len(resources)} tables"
    )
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
                "message": (
                    "One or more tables do not exist in the catalog"
                ),
                "type": "table_validation_error",
                "non_existing_tables": validation_result["non_existing"],
                "total_tables_checked": len(resources),
                "invalid_tables_count": len(
                    validation_result["non_existing"]
                ),
                "help": (
                    "Verify that all tables exist in the specified "
                    "datasource and database"
                ),
            },
        )
    logger.info(f"Table validation successful for {len(resources)} tables")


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
    logger.info(f"Permission check successful for user {user_id}")


@handle_http_errors("execution_error", "query execution")
@log_operation("query execution")
def submit_query_execution(sql: str) -> Dict[str, Any]:
    """
    Submit a query for execution.

    Args:
        sql: Normalized SQL query to execute

    Returns:
        Dictionary with execution details

    Raises:
        HTTPException: If query execution fails
    """
    exec_id = EXEC.start(sql)
    logger.info(f"Query submitted successfully with execution ID: {exec_id}")
    return {
        "execution_id": exec_id,
        "message": "Query submitted successfully",
        "status": "submitted",
    }


@handle_http_errors("status_error", "status check")
@log_operation("status check")
def get_query_status(execution_id: str) -> Dict[str, Any]:
    """
    Get the status of a query execution.

    Args:
        execution_id: The execution ID to check

    Returns:
        Dictionary with execution status and metrics

    Raises:
        HTTPException: If execution ID is not found or status check fails
    """
    st = EXEC.status(execution_id)
    logger.info(f"Retrieved status for execution {execution_id}")
    return {
        "status": st.status,
        "bytes_scanned": st.bytes_scanned,
        "duration_ms": st.duration_ms,
        "cost_usd": st.cost_usd,
    }


@log_operation("query submission")
async def process_query_submission(
    sql: str, datasource: str, database: str, user_id: str
) -> Dict[str, Any]:
    """
    Complete query submission process with all validations.

    Args:
        sql: SQL query to execute
        datasource: Data source name
        database: Database name
        user_id: User ID submitting the query

    Returns:
        Dictionary with execution details

    Raises:
        HTTPException: If any validation or execution step fails
    """
    # Step 1: Validate SQL and extract resources
    resources = validate_sql_query(sql, datasource, database)

    # Step 2: Validate table resources exist
    await validate_table_resources(resources)

    # Step 3: Check user permissions
    await check_user_permissions(user_id, resources)

    # Step 4: Submit query for execution
    return submit_query_execution(sql)
