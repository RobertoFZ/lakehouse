"""
Permission utility functions
"""

import logging
import re
from functools import lru_cache
from typing import List, Dict, Any, Tuple
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from app.models import UserRole, Permission

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1024)
def _pat(p: str) -> re.Pattern:
    """Compile and cache regex pattern for permission matching."""
    return re.compile(f"^{p}$")


def is_match(resource: str, pattern: str) -> bool:
    """
    Check if a resource matches a permission pattern.

    Args:
        resource: The resource to check
        pattern: The permission pattern to match against

    Returns:
        True if the resource matches the pattern, False otherwise
    """
    return bool(_pat(pattern).match(resource))


def get_user_roles(session, user_id: str) -> List[str]:
    """
    Get role IDs for a user.

    Args:
        session: Database session
        user_id: User ID to get roles for

    Returns:
        List of role IDs for the user

    Raises:
        HTTPException: If database error occurs
    """
    try:
        result = session.execute(
            select(UserRole.role_id).where(UserRole.user_id == user_id)
        ).all()
        return [r[0] for r in result]
    except SQLAlchemyError as e:
        logger.error(f"Database error while fetching user roles: {e}")
        raise HTTPException(status_code=500, detail="Database error")


def get_permission_patterns(session, role_ids: List[str], action: str) -> List[str]:
    """
    Get permission patterns for given roles and action.

    Args:
        session: Database session
        role_ids: List of role IDs
        action: Action to get patterns for

    Returns:
        List of permission patterns

    Raises:
        HTTPException: If database error occurs
    """
    try:
        result = session.execute(
            select(Permission.resource_pattern).where(
                Permission.role_id.in_(role_ids),
                Permission.action == action,
            )
        ).all()
        return [r[0] for r in result]
    except SQLAlchemyError as e:
        logger.error(f"Database error while fetching permissions: {e}")
        raise HTTPException(status_code=500, detail="Database error")


def check_resource_permissions(resources: List[str], patterns: List[str]) -> List[str]:
    """
    Check which resources are denied based on patterns.

    Args:
        resources: List of resources to check
        patterns: List of permission patterns

    Returns:
        List of denied resources
    """
    denied = []
    for resource in resources:
        if not any(is_match(resource, pattern) for pattern in patterns):
            denied.append(resource)
    return denied


def validate_user_roles(session, user_id: str) -> Tuple[List[str], Dict[str, Any]]:
    """
    Validate and get user roles with structured response.

    Args:
        session: Database session
        user_id: User ID to validate

    Returns:
        Tuple of (role_ids, response_data)

    Raises:
        HTTPException: If database error occurs
    """
    role_ids = get_user_roles(session, user_id)

    if not role_ids:
        logger.info(f"User {user_id} has no roles assigned")
        return [], {
            "decision": "DENY",
            "effective_roles": [],
            "constraints": {},
        }

    return role_ids, {}


def validate_permission_patterns(
    session, role_ids: List[str], action: str, user_id: str
) -> Tuple[List[str], Dict[str, Any]]:
    """
    Validate and get permission patterns with structured response.

    Args:
        session: Database session
        role_ids: List of role IDs
        action: Action to validate
        user_id: User ID for logging

    Returns:
        Tuple of (patterns, response_data)

    Raises:
        HTTPException: If database error occurs
    """
    patterns = get_permission_patterns(session, role_ids, action)

    if not patterns:
        logger.info(
            f"No permission patterns found for user {user_id}, "
            f"roles: {role_ids}, action: {action}"
        )
        return [], {
            "decision": "DENY",
            "effective_roles": role_ids,
            "constraints": {},
        }

    return patterns, {}


def check_permissions_for_user(
    session, user_id: str, action: str, resources: List[str]
) -> Dict[str, Any]:
    """
    Complete permission check for a user with all validation logic.

    Args:
        session: Database session
        user_id: User ID to check permissions for
        action: Action to check
        resources: List of resources to check

    Returns:
        Dictionary with permission check result

    Raises:
        HTTPException: If database error occurs
    """
    # Validate user roles
    role_ids, role_response = validate_user_roles(session, user_id)
    if role_response:
        return role_response

    # Validate permission patterns
    patterns, pattern_response = validate_permission_patterns(
        session, role_ids, action, user_id
    )
    if pattern_response:
        return pattern_response

    # Check resource permissions
    denied = check_resource_permissions(resources, patterns)
    decision = "ALLOW" if not denied else "DENY"

    logger.info(
        f"Permission check result for user {user_id}: "
        f"{decision}, denied: {len(denied)}/{len(resources)}"
    )

    return {
        "decision": decision,
        "denied": denied,
        "effective_roles": role_ids,
        "constraints": {},
    }
