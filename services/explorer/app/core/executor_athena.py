"""
Athena query executor
"""

import boto3
import os
from typing import Any, List, Optional, Tuple
from app.core.executor import QueryExecutor, QueryStatus


class AthenaExecutor(QueryExecutor):
    """
    Athena query executor
    """

    def __init__(self):
        self.client = boto3.client(
            "athena", region_name=os.getenv("AWS_REGION", "us-east-1")
        )
        self.workgroup = os.getenv("ATHENA_WORKGROUP", "primary")
        self.output_s3 = os.getenv("ATHENA_OUTPUT_S3")
        if not self.output_s3:
            raise RuntimeError("ATHENA_OUTPUT_S3 is required for Athena executor")

    def start(self, sql: str) -> str:
        """
        Start a new query execution.

        Args:
            sql: The SQL query to execute

        Returns:
            The execution ID
        """

        # Prepare the start_query_execution parameters
        params = {
            "QueryString": sql,
            "WorkGroup": self.workgroup,
        }

        # Only add ResultConfiguration if output_s3 is provided and workgroup
        # doesn't have managed results. This avoids the conflict between
        # ManagedQueryResultsConfiguration and ResultConfiguration
        if self.output_s3:
            params["ResultConfiguration"] = {"OutputLocation": self.output_s3}

        try:
            resp = self.client.start_query_execution(**params)
            return resp["QueryExecutionId"]
        except Exception as e:
            error_msg = (
                "ManagedQueryResultsConfiguration and ResultConfiguration "
                "cannot be set together"
            )
            if error_msg in str(e):
                # Retry without ResultConfiguration if workgroup has managed results
                params.pop("ResultConfiguration", None)
                resp = self.client.start_query_execution(**params)
                return resp["QueryExecutionId"]
            else:
                raise e

    def status(self, execution_id: str) -> QueryStatus:
        """
        Get the status of a query execution.

        Args:
            execution_id: The execution ID to check

        Returns:
            The query status
        """
        q = self.client.get_query_execution(QueryExecutionId=execution_id)[
            "QueryExecution"
        ]
        state = q["Status"]["State"]
        stats = q.get("Statistics", {}) or {}
        bytes_scanned = int(stats.get("DataScannedInBytes", 0))
        dur_ms = int(stats.get("EngineExecutionTimeInMillis", 0))
        cost = (bytes_scanned / (1024**4)) * 5.0  # ~$5/TB
        return QueryStatus(state, bytes_scanned, dur_ms, cost)

    def results(
        self, execution_id: str, next_token: Optional[str] = None, page_size: int = 1000
    ) -> Tuple[List[str], List[List[Any]], Optional[str]]:
        """
        Get the results of a query execution.

        Args:
            execution_id: The execution ID to get results for
            next_token: Pagination token for next page
            page_size: Number of rows to return per page

        Returns:
            Query results with columns, rows, and pagination info
        """
        kwargs = {"QueryExecutionId": execution_id, "MaxResults": page_size}
        if next_token:
            kwargs["NextToken"] = next_token
        resp = self.client.get_query_results(**kwargs)
        cols = [
            c["Label"] for c in resp["ResultSet"]["ResultSetMetadata"]["ColumnInfo"]
        ]
        rows = []
        # If first page, Athena includes header row, skip it
        start_index = 1 if not next_token else 0
        for row in resp["ResultSet"]["Rows"][start_index:]:
            rows.append([f.get("VarCharValue") for f in row.get("Data", [])])
        nt = resp.get("NextToken")
        return cols, rows, nt
