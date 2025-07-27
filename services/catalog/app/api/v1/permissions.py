"""
Permissions API
"""

from fastapi import APIRouter
from sqlalchemy import select
from app.config.database import SessionLocal
from app.models import UserRole, Permission
from app.utils.permissions import is_match
from app.schemas.permissions import PermissionCheckIn

router = APIRouter(prefix="/v1/permissions", tags=["permissions"])


@router.post("/check")
def check_permissions(payload: PermissionCheckIn):
    """
    Check permissions for a list of resources.

    Args:
        payload: Permission check input.
    """
    with SessionLocal() as s:
        role_ids = [
            r[0]
            for r in s.execute(
                select(UserRole.role_id).where(
                    UserRole.user_id == payload.user_id
                )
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
