"""
Permission utility functions
"""

import re
from functools import lru_cache


@lru_cache(maxsize=1024)
def _pat(p: str) -> re.Pattern:
    """Compile and cache regex pattern for permission matching."""
    q = re.escape(p).replace(r"\*", ".*")
    return re.compile(f"^{q}$")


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
