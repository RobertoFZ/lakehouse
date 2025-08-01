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
    tables = []
    
    for t in node.find_all(exp.Table):
        # Handle Trino's catalog.schema.table format
        catalog = t.catalog or datasource
        schema = t.db or database or "default"
        name = t.name
        
        if not name:
            continue
            
        # Build fully qualified table name
        if catalog and schema:
            table_ref = f"{catalog}.{schema}.{name}"
        elif catalog:
            table_ref = f"{catalog}.{name}"
        else:
            table_ref = name
            
        tables.append(table_ref)
    
    # Remove duplicates while preserving order
    out = []
    for r in tables:
        if r not in out:
            out.append(r)
    return out


def convert_trino_to_athena_sql(
    sql: str, default_catalog: str = None, default_schema: str = None
) -> str:
    """
    Convert Trino SQL query to Athena-compatible format.
    
    Args:
        sql: Trino SQL query or normal SQL query
        default_catalog: Default catalog for unqualified tables
        default_schema: Default schema for unqualified tables
        
    Returns:
        Athena-compatible SQL query
    """
    # Validate SQL by parsing it
    node = sqlglot.parse_one(sql, read="trino")
    
    # Update table references to use fully qualified names for Athena
    for t in node.find_all(exp.Table):
        # For Athena, we need database.table format
        # If no database is specified, use the default_schema
        if not t.db and default_schema:
            # Create a new table reference with the schema
            new_table = exp.Table(
                this=t.this,
                db=default_schema,
                catalog=None  # Athena doesn't use catalogs
            )
            # Replace the old table reference
            t.replace(new_table)
        elif t.catalog:
            # Remove catalog prefix if present (Athena doesn't use catalogs)
            new_table = exp.Table(
                this=t.this,
                db=t.db,
                catalog=None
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


def convert_to_trino_sql(
    sql: str, default_catalog: str = None, default_schema: str = None
) -> str:
    """
    Convert SQL query to Trino-compatible format.
    
    Args:
        sql: Original SQL query
        default_catalog: Default catalog to use for unqualified tables
        default_schema: Default schema to use for unqualified tables
        
    Returns:
        Trino-compatible SQL query
    """
    node = sqlglot.parse_one(sql, read="trino")
    
    # Update table references to use fully qualified names
    for t in node.find_all(exp.Table):
        needs_update = False
        new_catalog = t.catalog
        new_db = t.db
        
        if not t.catalog and default_catalog:
            new_catalog = default_catalog
            needs_update = True
        if not t.db and default_schema:
            new_db = default_schema
            needs_update = True
            
        if needs_update:
            new_table = exp.Table(
                this=t.this,
                db=new_db,
                catalog=new_catalog
            )
            t.replace(new_table)
    
    return node.sql(dialect="trino")
