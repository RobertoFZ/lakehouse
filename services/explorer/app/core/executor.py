"""
Query execution core logic
"""

from typing import Any, List, Optional, Tuple


class QueryStatus:
    """Query execution status information."""

    def __init__(
        self,
        status: str,
        state_change_reason: str,
        bytes_scanned: int = 0,
        duration_ms: int = 0,
        cost_usd: float = 0.0,
    ):
        self.status = status
        self.state_change_reason = state_change_reason
        self.bytes_scanned = bytes_scanned
        self.duration_ms = duration_ms
        self.cost_usd = cost_usd


class QueryExecutor:
    """Base query executor interface."""

    def start(self, sql: str) -> str:
        """Start query execution and return execution ID."""

    def status(self, execution_id: str) -> QueryStatus:
        """Get execution status."""

    def results(
        self, execution_id: str, next_token: Optional[str] = None, 
        page_size: int = 1000
    ) -> Tuple[List[str], List[List[Any]], Optional[str]]:
        """Get query results."""


def get_executor():
    """Get the appropriate query executor based on configuration."""
    from app.core.executor_athena import AthenaExecutor
    return AthenaExecutor()
