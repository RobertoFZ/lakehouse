from fastapi import APIRouter, HTTPException, Depends
from ...sql_utils import (
    normalize_and_validate,
    extract_tables,
    SqlValidationError,
)
from ...executor import get_executor
from ...perm_client import check_permissions
from ...auth import current_user
from ...schemas.query import QueryIn

router = APIRouter(prefix="/v1/query", tags=["query"])

EXEC = get_executor()


@router.post("")
async def submit_query(payload: QueryIn, user_id: str = Depends(current_user)):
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
    st = EXEC.status(execution_id)
    return {
        "status": st.status,
        "bytes_scanned": st.bytes_scanned,
        "duration_ms": st.duration_ms,
        "cost_usd": st.cost_usd,
    }


@router.get("/{execution_id}/results")
async def get_results(
    execution_id: str, next_token: str | None = None, page_size: int = 1000
):
    cols, rows, nt = EXEC.results(execution_id, next_token, page_size)
    return {"columns": cols, "rows": rows, "next_token": nt} 