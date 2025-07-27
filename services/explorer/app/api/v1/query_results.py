"""
Query results endpoints
"""

from fastapi import APIRouter
from app.core.executor import get_executor

router = APIRouter(prefix="/v1/query", tags=["query-results"])

EXEC = get_executor()


@router.get("/{execution_id}/results")
async def get_results(
    execution_id: str, next_token: str | None = None, page_size: int = 1000
):
    """
    Get the results of a completed query execution.

    Args:
        execution_id: The execution ID to get results for
        next_token: Pagination token for next page
        page_size: Number of rows to return per page

    Returns:
        Query results with columns, rows, and pagination info
    """
    cols, rows, nt = EXEC.results(execution_id, next_token, page_size)
    return {"columns": cols, "rows": rows, "next_token": nt}
