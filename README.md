# db-audit-triggers

Auto-generates SQLite INSERT/UPDATE/DELETE audit triggers writing JSON old/new values into an audit log table. Written in Python for storage engines, SQLite internals, and caching, it runs locally and its test suite is fully testable offline.

## Problem

Application-level audit hooks get bypassed. Database triggers capture every change regardless of writer, storing full row snapshots as JSON.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo audit trail:

```bash
db-audit-triggers --json
```

3. Install on your tables:

```bash
python3 -c "import sqlite3; from db_audit_triggers import install_audit; c=sqlite3.connect('app.db'); print(install_audit(c, ['items']))"
```

## Architecture

For each table, triggers serialize all columns via `json_object(CAST(... AS TEXT))` for NEW and OLD rows into `audit_log(id, table_name, row_id, action, changed_at, old/new_values)`.

## Usage

```python
from db_audit_triggers import install_audit, read_audit

install_audit(conn, ["items"])
print(read_audit(conn))
```

CLI flags: `--db PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
