"""
Athena query executor
"""

import boto3
import os
from typing import Any, List, Optional, Tuple
from fastapi import HTTPException
from botocore.exceptions import ClientError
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
        params = {
            "QueryString": sql,
            "WorkGroup": self.workgroup,
            "ResultConfiguration": {"OutputLocation": self.output_s3},
        }
        resp = self.client.start_query_execution(**params)
        return resp["QueryExecutionId"]

    def status(self, execution_id: str) -> QueryStatus:
        """
        Get the status of a query execution.

        Args:
            execution_id: The execution ID to check

        Returns:
            The query status

        Raises:
            HTTPException: If execution ID is not found
        """
        try:
            q = self.client.get_query_execution(QueryExecutionId=execution_id)[
                "QueryExecution"
            ]
            state = q["Status"]["State"]
            stats = q.get("Statistics", {}) or {}
            bytes_scanned = int(stats.get("DataScannedInBytes", 0))
            dur_ms = int(stats.get("EngineExecutionTimeInMillis", 0))
            cost = (bytes_scanned / (1024**4)) * 5.0  # ~$5/TB
            return QueryStatus(state, bytes_scanned, dur_ms, cost)
        except ClientError as e:
            # Safely extract error code from response
            error_code = None
            if hasattr(e, "response") and e.response:
                error_info = e.response.get("Error", {})
                error_code = error_info.get("Code")

            if error_code != "InvalidRequestException":
                # Re-raise other client errors
                raise

            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Query execution not found",
                    "message": (f"Query execution {execution_id} was not found"),
                    "type": "query_not_found",
                    "execution_id": execution_id,
                    "help": ("Verify the execution ID is correct and try again"),
                },
            )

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

        Raises:
            HTTPException: If execution ID is not found
        """
        try:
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
        except ClientError as e:
            # Safely extract error code from response
            error_code = None
            if hasattr(e, "response") and e.response:
                error_info = e.response.get("Error", {})
                error_code = error_info.get("Code")

            if error_code != "InvalidRequestException":
                # Re-raise other client errors
                raise

            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Query execution not found",
                    "message": (f"Query execution {execution_id} was not found"),
                    "type": "query_not_found",
                    "execution_id": execution_id,
                    "help": ("Verify the execution ID is correct and try again"),
                },
            )
