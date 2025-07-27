import re
from functools import lru_cache


@lru_cache(maxsize=1024)
def _pat(p: str) -> re.Pattern:
    q = re.escape(p).replace(r"\*", ".*")
    return re.compile(f"^{q}$")


def is_match(resource: str, pattern: str) -> bool:
    return bool(_pat(pattern).match(resource))
