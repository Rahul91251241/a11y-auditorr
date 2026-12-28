import sqlite3
from datetime import datetime

DB_FILE = "history.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER,
            url TEXT,
            rule_id TEXT,
            impact TEXT,
            elements INTEGER
        )
    """)
    return conn


def save_run(results):
    """Ek poora scan (saari sites) database mein save karta hai."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO runs (created_at) VALUES (?)",
        (datetime.now().isoformat(timespec="seconds"),),
    )
    run_id = cur.lastrowid

    for r in results:
        for v in r["violations"]:
            cur.execute(
                "INSERT INTO issues (run_id, url, rule_id, impact, elements) VALUES (?, ?, ?, ?, ?)",
                (run_id, r["url"], v["id"], v.get("impact") or "minor", len(v["nodes"])),
            )

    conn.commit()
    conn.close()
    return run_id


def get_issue_keys(conn, run_id):
    rows = conn.execute(
        "SELECT url, rule_id FROM issues WHERE run_id = ?", (run_id,)
    ).fetchall()
    return set(rows)


def compare_last_two_runs():
    """Pichle do scans compare karta hai: new, fixed, unchanged."""
    conn = get_connection()
    rows = conn.execute("SELECT id FROM runs ORDER BY id DESC LIMIT 2").fetchall()

    if len(rows) < 2:
        conn.close()
        return None

    new_id, old_id = rows[0][0], rows[1][0]
    new_set = get_issue_keys(conn, new_id)
    old_set = get_issue_keys(conn, old_id)
    conn.close()

    return {
        "new": new_set - old_set,
        "fixed": old_set - new_set,
        "unchanged": new_set & old_set,
    }