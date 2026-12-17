"""CLI for db-audit-triggers."""

from __future__ import annotations

import argparse
import json
import sqlite3

from . import __version__
from .core import install_audit, read_audit


def build_parser():
    p = argparse.ArgumentParser(prog="db-audit-triggers", description="Audit trigger demo.")
    p.add_argument("--db", default=":memory:")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = sqlite3.connect(args.db)
    conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    install_audit(conn, ["items"])
    conn.execute("INSERT INTO items VALUES (1, 'widget')")
    conn.execute("UPDATE items SET name = 'gadget' WHERE id = 1")
    conn.execute("DELETE FROM items WHERE id = 1")
    conn.commit()
    result = {"audit": read_audit(conn)}
    conn.close()
    print(json.dumps(result, indent=2) if args.json else f"entries={len(result['audit'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
