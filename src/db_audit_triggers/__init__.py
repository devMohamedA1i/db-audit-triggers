"""SQLite audit-log trigger generator."""

from .core import audit_table_ddl, install_audit, read_audit, triggers_for_table

__version__ = "0.1.0"
__all__ = [
    "audit_table_ddl",
    "install_audit",
    "read_audit",
    "triggers_for_table",
]
