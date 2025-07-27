import sqlglot
from sqlglot import expressions as exp


class SqlValidationError(Exception):
    pass


def normalize_and_validate(sql: str) -> str:
    parsed_list = sqlglot.parse(sql, read="postgres")
    if len(parsed_list) != 1:
        raise SqlValidationError("Multiple statements are not allowed")
    node = parsed_list[0]
    if not isinstance(node, exp.Select):
        raise SqlValidationError("Only SELECT statements are allowed")
    return node.sql(dialect="postgres")


def extract_tables(
    sql: str, default_catalog: str | None = None, 
    default_schema: str | None = None
) -> list[str]:
    node = sqlglot.parse_one(sql, read="postgres")
    tables = []
    for t in node.find_all(exp.Table):
        cat = (t.catalog or default_catalog or "").strip()
        sch = (t.db or t.this.args.get("db") or default_schema or "").strip()
        name = t.name
        if not name:
            continue
        if not sch:
            raise SqlValidationError(
                "Table references must include schema "
                "(or provide default_schema)."
            )
        if not cat and default_catalog:
            cat = default_catalog
        if not cat:
            raise SqlValidationError(
                "Table references must include catalog "
                "(or provide default_catalog)."
            )
        tables.append(f"{cat}.{sch}.{name}")
    out = []
    for r in tables:
        if r not in out:
            out.append(r)
    return out
