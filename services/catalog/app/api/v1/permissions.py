"""
Permissions API
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.permissions import PermissionCheckIn, PermissionCheckOut
from app.utils.permissions import check_permissions_for_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/v1/permissions", tags=["permissions"])


@router.post("/check", response_model=PermissionCheckOut)
def check_permissions(
    payload: PermissionCheckIn, db: Session = Depends(get_db)
) -> PermissionCheckOut:
    """
    Check permissions for a list of resources.

    Args:
        payload: Permission check input containing user_id, action, and
                resources.
        db: Database session (injected by FastAPI)

    Returns:
        PermissionCheckOut: Permission check result with decision and details.

    Raises:
        HTTPException: If database errors occur or invalid input is provided.
    """
    logger.info(
        f"Checking permissions for user {payload.user_id}, "
        f"action: {payload.action}, "
        f"resources: {len(payload.resources)}"
    )

    try:
        result = check_permissions_for_user(
            db, payload.user_id, payload.action, payload.resources
        )
        return PermissionCheckOut(**result)
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error in check_permissions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
