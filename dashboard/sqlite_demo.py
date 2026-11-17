"""Three facts about the SQLite store of sfw, each shown with the real code. Run from this directory:
uv run python sqlite_demo.py"""

import sqlite3
import tempfile
from pathlib import Path

from sfw import store
from sfw.reports import load_run
from tests.samples import write_history

with tempfile.TemporaryDirectory() as tmp:
    folders = write_history(Path(tmp) / "history")
    db = str(Path(tmp) / "sfw.db")

    print("1. a retried publish stores the run once")
    conn = store.connect(db)
    first = store.add_run(conn, load_run(folders[0]))
    again = store.add_run(conn, load_run(folders[0]))
    rows = conn.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
    print(f"   first call returned {first}, second call returned {again}, rows in runs: {rows}")

    print("2. foreign keys are a setting of the connection")
    for label, make in (("store.connect", lambda: store.connect(db)), ("plain sqlite3.connect", lambda: sqlite3.connect(db))):
        conn = make()
        run_id = store.add_run(store.connect(db), load_run(folders[1]))
        conn.execute("DELETE FROM runs WHERE id = ?", (run_id,))
        conn.commit()
        left = conn.execute("SELECT COUNT(*) FROM cases WHERE run_id = ?", (run_id,)).fetchone()[0]
        print(f"   {label:<22} deleted run {run_id}: {left} cases left behind")
        conn.execute("DELETE FROM cases WHERE run_id = ?", (run_id,))
        conn.commit()

    print("3. a second writer waits, and fails when the first does not finish")
    writer = sqlite3.connect(db, isolation_level=None)
    writer.execute("BEGIN IMMEDIATE")
    other = sqlite3.connect(db, timeout=0.2)
    try:
        other.execute("INSERT INTO stages VALUES (1, 'x', 'passed', 0)")
    except sqlite3.OperationalError as error:
        print(f"   after 0.2 s: sqlite3.OperationalError: {error}")
    writer.execute("ROLLBACK")
