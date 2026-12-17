import json
import sqlite3

from db_audit_triggers import install_audit, read_audit
from db_audit_triggers.cli import main


def make_conn():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.commit()
    return conn


def test_insert_update_delete_audited():
    conn = make_conn()
    install_audit(conn, ["items"])
    conn.execute("INSERT INTO items VALUES (1, 'widget')")
    conn.execute("UPDATE items SET name = 'gadget' WHERE id = 1")
    conn.execute("DELETE FROM items WHERE id = 1")
    conn.commit()
    entries = read_audit(conn)
    assert [e["action"] for e in entries] == ["INSERT", "UPDATE", "DELETE"]
    assert entries[0]["new_values"] == {"id": "1", "name": "widget"}
    assert entries[1]["old_values"]["name"] == "widget"
    assert entries[2]["old_values"]["name"] == "gadget"


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["audit"]) == 3
