"""
Query execution endpoints
"""

from fastapi import APIRouter, Depends
from app.utils.auth import current_user
from app.schemas.query import QueryIn
from app.utils.query import process_query_submission, get_query_status

router = APIRouter(prefix="/v1/query", tags=["query-execution"])


@router.post("")
async def submit_query(payload: QueryIn, user_id: str = Depends(current_user)):
    """
    Submit a new query for execution.

    Args:
        payload: Query input parameters
        user_id: Current user ID

    Returns:
        Execution ID for tracking the query

    Raises:
        HTTPException: If validation, permission, or execution errors occur
    """
    return await process_query_submission(
        sql=payload.sql,
        datasource=payload.datasource,
        database=payload.database,
        user_id=user_id,
    )


@router.get("/{execution_id}")
async def get_status(execution_id: str):
    """
    Get the status of a query execution with Redis caching.

    Args:
        execution_id: The execution ID to check

    Returns:
        Current execution status and metrics

    Raises:
        HTTPException: If execution ID is not found or status check fails
    """
    return get_query_status(execution_id)
