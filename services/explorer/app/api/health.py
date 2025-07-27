"""
Health API
"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/healthz")
def health():
    """
    Health check endpoint.
    """
    return {"ok": True}
