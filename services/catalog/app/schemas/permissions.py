"""
Permission schemas
"""

from pydantic import BaseModel
from typing import Dict, List, Any


class PermissionCheckIn(BaseModel):
    """Input schema for permission check requests."""

    user_id: str
    action: str = "SELECT"
    resources: list[str]


class PermissionCheckOut(BaseModel):
    """Output schema for permission check responses."""

    decision: str  # "ALLOW" or "DENY"
    denied: List[str]
    effective_roles: List[str]
    constraints: Dict[str, Any]
