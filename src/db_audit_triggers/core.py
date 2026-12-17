"""Auto-generated SQLite audit-log triggers for INSERT/UPDATE/DELETE."""

from __future__ import annotations

import json


def _quote(name):
    return '"' + str(name).replace('"', '""') + '"'


def audit_table_ddl(table="audit_log"):
    return (
        f"CREATE TABLE IF NOT EXISTS {_quote(table)} (\n"
        "    id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "    table_name TEXT NOT NULL,\n"
        "    row_id TEXT,\n"
        "    action TEXT NOT NULL,\n"
        "    changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,\n"
        "    old_values TEXT,\n"
        "    new_values TEXT\n"
        ")"
    )


def triggers_for_table(conn, table, audit_table="audit_log", id_column="id"):
    cols = [r[1] for r in conn.execute(f"PRAGMA table_info({_quote(table)})")]
    if not cols:
        raise ValueError(f"unknown table: {table}")

    # Build json_object expressions; NEW/Old refs differ per trigger.
    def json_expr(prefix):
        parts = ", ".join(f"'{c}', CAST({prefix}.{_quote(c)} AS TEXT)" for c in cols)
        return f"json_object({parts})"

    new_expr = json_expr("NEW")
    old_expr = json_expr("OLD")
    statements = [
        audit_table_ddl(audit_table) + ";",
        (
            f"CREATE TRIGGER IF NOT EXISTS {_quote(f'audit_{table}_insert')} "
            f"AFTER INSERT ON {_quote(table)} BEGIN\n"
            f"  INSERT INTO {_quote(audit_table)} (table_name, row_id, action, "
            f"old_values, new_values) "
            f"VALUES ('{table}', CAST(NEW.{_quote(id_column)} AS TEXT), 'INSERT', NULL, "
            f"{new_expr});\n"
            "END;"
        ),
        (
            f"CREATE TRIGGER IF NOT EXISTS {_quote(f'audit_{table}_update')} "
            f"AFTER UPDATE ON {_quote(table)} BEGIN\n"
            f"  INSERT INTO {_quote(audit_table)} (table_name, row_id, action, "
            f"old_values, new_values) "
            f"VALUES ('{table}', CAST(NEW.{_quote(id_column)} AS TEXT), 'UPDATE', {old_expr}, "
            f"{new_expr});\n"
            "END;"
        ),
        (
            f"CREATE TRIGGER IF NOT EXISTS {_quote(f'audit_{table}_delete')} "
            f"AFTER DELETE ON {_quote(table)} BEGIN\n"
            f"  INSERT INTO {_quote(audit_table)} (table_name, row_id, action, "
            f"old_values, new_values) "
            f"VALUES ('{table}', CAST(OLD.{_quote(id_column)} AS TEXT), 'DELETE', {old_expr}, "
            f"NULL);\n"
            "END;"
        ),
    ]
    return statements


def install_audit(conn, tables, audit_table="audit_log"):
    statements = []
    for table in tables or []:
        statements.extend(triggers_for_table(conn, table, audit_table=audit_table))
    for stmt in statements:
        conn.execute(stmt)
    conn.commit()
    return {"tables": list(tables or []), "statements": len(statements)}


def read_audit(conn, audit_table="audit_log", table=None, limit=100):
    sql = f"SELECT * FROM {_quote(audit_table)}"
    params = []
    if table:
        sql += " WHERE table_name = ?"
        params.append(str(table))
    sql += " ORDER BY id LIMIT ?"
    params.append(int(limit))
    rows = conn.execute(sql, params).fetchall()
    cols = [d[0] for d in conn.execute(sql, params).description or []]
    out = []
    for row in rows:
        record = dict(zip(cols, row, strict=True))
        for key in ("old_values", "new_values"):
            raw = record.get(key)
            record[key] = json.loads(raw) if raw else None
        out.append(record)
    return out
