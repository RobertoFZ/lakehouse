"""
Query results endpoints
"""

from fastapi import APIRouter
from app.utils.query import get_query_results

router = APIRouter(prefix="/v1/query", tags=["query-results"])


@router.get("/{execution_id}/results")
async def get_results(
    execution_id: str, next_token: str | None = None, page_size: int = 1000
):
    """
    Get the results of a completed query execution with Redis caching.

    Args:
        execution_id: The execution ID to get results for
        next_token: Pagination token for next page
        page_size: Number of rows to return per page

    Returns:
        Query results with columns, rows, and pagination info
    """
    return get_query_results(execution_id, next_token, page_size)
