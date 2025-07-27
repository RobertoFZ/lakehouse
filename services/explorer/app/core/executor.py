"""
Query execution core logic
"""

import os
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple


class QueryStatus:
    """Query execution status information."""

    def __init__(
        self,
        status: str,
        bytes_scanned: int = 0,
        duration_ms: int = 0,
        cost_usd: float = 0.0,
    ):
        self.status = status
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


class MockExecutor(QueryExecutor):
    """Mock query executor for development/testing."""

    def __init__(self):
        self._runs: Dict[str, Dict[str, Any]] = {}

    def start(self, sql: str) -> str:
        """Start a mock query execution."""
        eid = uuid.uuid4().hex[:16]
        self._runs[eid] = {
            "sql": sql,
            "start": time.time(),
            "rows": [[i, f"row-{i}"] for i in range(1, 5001)],
            "cols": ["id", "value"],
        }
        return eid

    def status(self, execution_id: str) -> QueryStatus:
        """Get mock execution status."""
        return QueryStatus(
            "SUCCEEDED", bytes_scanned=123456, duration_ms=150, cost_usd=0.0
        )

    def results(
        self, execution_id: str, next_token: Optional[str] = None, 
        page_size: int = 1000
    ):
        """Get mock query results."""
        run = self._runs[execution_id]
        rows = run["rows"]
        start = int(next_token) if next_token else 0
        end = min(start + page_size, len(rows))
        nt = str(end) if end < len(rows) else None
        return run["cols"], rows[start:end], nt


def get_executor():
    """Get the appropriate query executor based on configuration."""
    if os.getenv("EXECUTOR", "mock") == "athena":
        from app.core.executor_athena import AthenaExecutor
        return AthenaExecutor()
    return MockExecutor()
