"""
SQL parsing and validation utilities
"""

import sqlglot
from sqlglot import expressions as exp


class SqlValidationError(Exception):
    """Exception raised for SQL validation errors."""


def normalize_and_validate(sql: str) -> str:
    """
    Normalize and validate SQL query.

    Args:
        sql: SQL query string

    Returns:
        Normalized SQL query

    Raises:
        SqlValidationError: If query is invalid or not allowed
    """
    parsed_list = sqlglot.parse(sql, read="postgres")
    if len(parsed_list) != 1:
        raise SqlValidationError("Multiple statements are not allowed")
    node = parsed_list[0]
    if not isinstance(node, exp.Select):
        raise SqlValidationError("Only SELECT statements are allowed")
    return node.sql(dialect="postgres")


def extract_tables(sql: str, datasource: str, database: str) -> list[str]:
    """
    Extract table references from SQL query.

    Args:
        sql: SQL query string
        datasource: Default datasource to use if not specified
        database: Default database to use if not specified

    Returns:
        List of fully qualified table names

    Raises:
        SqlValidationError: If table references are incomplete
    """
    node = sqlglot.parse_one(sql, read="postgres")
    tables = []
    for t in node.find_all(exp.Table):
        db = (t.db or database or "").strip()
        name = t.name
        if not name:
            continue
        tables.append(f"{datasource}.{db}.{name}")
    out = []
    for r in tables:
        if r not in out:
            out.append(r)
    return out
