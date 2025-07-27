"""
Query execution endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from app.utils.sql import (
    normalize_and_validate,
    extract_tables,
    SqlValidationError,
)
from app.core.executor import get_executor
from app.clients.catalog import check_permissions
from app.utils.auth import current_user
from app.schemas.query import QueryIn

router = APIRouter(prefix="/v1/query", tags=["query-execution"])

EXEC = get_executor()


@router.post("")
async def submit_query(payload: QueryIn, user_id: str = Depends(current_user)):
    """
    Submit a new query for execution.

    Args:
        payload: Query input parameters
        user_id: Current user ID

    Returns:
        Execution ID for tracking the query
    """
    try:
        sql_norm = normalize_and_validate(payload.sql)
        resources = extract_tables(
            sql_norm, payload.default_catalog, payload.default_schema
        )
    except SqlValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    data = await check_permissions(user_id, resources)
    if data.get("decision") != "ALLOW":
        raise HTTPException(
            status_code=403, detail={"denied": data.get("denied", [])}
        )

    exec_id = EXEC.start(sql_norm)
    return {"execution_id": exec_id}


@router.get("/{execution_id}")
async def get_status(execution_id: str):
    """
    Get the status of a query execution.

    Args:
        execution_id: The execution ID to check

    Returns:
        Current execution status and metrics
    """
    st = EXEC.status(execution_id)
    return {
        "status": st.status,
        "bytes_scanned": st.bytes_scanned,
        "duration_ms": st.duration_ms,
        "cost_usd": st.cost_usd,
    }
