"""
Permission schemas
"""

from pydantic import BaseModel


class PermissionCheckIn(BaseModel):
    """Input schema for permission check requests."""

    user_id: str
    action: str = "SELECT"
    resources: list[str]
