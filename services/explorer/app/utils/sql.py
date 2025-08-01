"""
SQL parsing and validation utilities
"""

import sqlglot
from sqlglot import expressions as exp


class SqlValidationError(Exception):
    """Exception raised for SQL validation errors."""


def normalize_and_validate(sql: str, dialect: str = "trino") -> str:
    """
    Normalize and validate SQL query.

    Args:
        sql: SQL query string
        dialect: SQL dialect to use (trino, postgres, etc.)

    Returns:
        Normalized SQL query

    Raises:
        SqlValidationError: If query is invalid or not allowed
    """
    parsed_list = sqlglot.parse(sql, read=dialect)
    if len(parsed_list) != 1:
        raise SqlValidationError("Multiple statements are not allowed")
    node = parsed_list[0]
    if not isinstance(node, exp.Select):
        raise SqlValidationError("Only SELECT statements are allowed")
    return node.sql(dialect=dialect)


def extract_tables(sql: str, datasource: str, database: str) -> list[str]:
    """
    Extract table references from SQL query.

    Args:
        sql: SQL query string
        datasource: Default datasource to use if not specified
        database: Default database to use if not specified

    Returns:
        List of fully qualified table names in format: catalog.schema.table

    Raises:
        SqlValidationError: If table references are incomplete
    """
    node = sqlglot.parse_one(sql, read="trino")
    
    # Extract and qualify table names
    tables = []
    for t in node.find_all(exp.Table):
        if not t.this:
            continue
            
        # Build fully qualified table name
        catalog = t.catalog or datasource
        schema = t.db or database or "default"
        
        # Create qualified name based on available parts
        parts = [part for part in [catalog, schema, str(t.this)] if part]
        table_ref = ".".join(parts)
        tables.append(table_ref)
    
    # Remove duplicates while preserving order
    return list(dict.fromkeys(tables))


def convert_trino_to_athena_sql(
    sql: str, datasource: str = None, database: str = None
) -> str:
    """
    Convert SQL query to Athena-compatible format.
    
    Args:
        sql: SQL query to execute
        datasource: Default catalog (datasource) for unqualified tables
        database: Default schema (database) for unqualified tables
        
    Returns:
        Athena-compatible SQL query with proper table qualification
    """
    # Validate SQL by parsing it
    node = sqlglot.parse_one(sql, read="trino")
    
    # Update table references to use fully qualified names for Athena
    for t in node.find_all(exp.Table):
        # Determine the catalog and schema to use
        catalog = t.catalog or datasource
        db = t.db or database
        
        # Only update if we have the necessary defaults and the table needs
        # qualification
        if (catalog and db) and (t.catalog != catalog or t.db != db):
            new_table = exp.Table(
                this=t.this,
                db=db,
                catalog=catalog
            )
            t.replace(new_table)
    
    return node.sql(dialect="trino")


def detect_sql_format(sql: str) -> str:
    """
    Detect if SQL is in Trino format or normal SQL format.
    
    Args:
        sql: SQL query to analyze
        
    Returns:
        'trino' if contains catalog.schema.table format, 'normal' otherwise
    """
    # Check if SQL contains catalog.schema.table pattern
    # This is a simple heuristic - you could make this more sophisticated
    if '.' in sql and sql.count('.') >= 2:
        # Look for patterns like catalog.schema.table
        words = sql.split()
        for word in words:
            if (word.count('.') >= 2 and not word.startswith("'") 
                    and not word.startswith('"')):
                return 'trino'
    return 'normal'
