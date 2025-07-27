"""
Authentication utilities
"""

import os
import jwt
from fastapi import Header, HTTPException

SECRET = os.getenv("JWT_DEV_SECRET", "devsecret")


def current_user(authorization: str = Header(None)) -> str:
    """
    Extract and validate user ID from JWT token.

    Args:
        authorization: Authorization header containing Bearer token

    Returns:
        User ID from token payload

    Raises:
        HTTPException: If token is missing or invalid
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        return payload["sub"]
    except Exception:
        raise HTTPException(401, "Invalid token")
