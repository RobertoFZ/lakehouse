from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import select, func
from .db import SessionLocal
from .models import UserRole, Permission, Table
from .perm import is_match

app = FastAPI(title="Catalog & Permissions", version="0.1.0")


@app.get("/healthz")
def health():
    return {"ok": True}


class PermissionCheckIn(BaseModel):
    user_id: str
    action: str = "SELECT"
    resources: list[str]


@app.post("/v1/permissions/check")
def check_permissions(payload: PermissionCheckIn):
    with SessionLocal() as s:
        role_ids = [
            r[0]
            for r in s.execute(
                select(UserRole.role_id).where(UserRole.user_id == payload.user_id)
            ).all()
        ]
        if not role_ids:
            return {
                "decision": "DENY",
                "denied": payload.resources,
                "effective_roles": [],
                "constraints": {},
            }
        patterns = [
            r[0]
            for r in s.execute(
                select(Permission.resource_pattern).where(
                    Permission.role_id.in_(role_ids),
                    Permission.action == payload.action,
                )
            ).all()
        ]
        denied = [
            res
            for res in payload.resources
            if not any(is_match(res, p) for p in patterns)
        ]
        decision = "ALLOW" if not denied else "DENY"
        return {
            "decision": decision,
            "denied": denied,
            "effective_roles": role_ids,
            "constraints": {},
        }


@app.get("/v1/catalog/tables")
def list_tables(
    db: str | None = None,
    schema: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
):
    with SessionLocal() as s:
        q = select(Table)
        if db:
            q = q.where(Table.db == db)
        if schema:
            q = q.where(Table.schema == schema)
        if search:
            q = q.where(Table.name.ilike(f"%{search}%"))
        total = s.execute(select(func.count()).select_from(q.subquery())).scalar_one()
        rows = (
            s.execute(q.limit(page_size).offset((page - 1) * page_size)).scalars().all()
        )
        items = [
            {
                "db": t.db,
                "schema": t.schema,
                "table": t.name,
                "columns": t.columns,
                "tags": t.tags,
            }
            for t in rows
        ]
        return {"items": items, "page": page, "total": total}
