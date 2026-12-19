import sqlite3
import datetime

DB_PATH = "servicedesk.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS assets (
        asset_id TEXT PRIMARY KEY,
        type TEXT,
        owner TEXT,
        warranty_until TEXT,
        status TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id TEXT,
        issue TEXT,
        priority TEXT,
        status TEXT,
        created_at TEXT
    )
    """)
    conn.commit()
    conn.close()

def query_asset(asset_id: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM assets WHERE asset_id = ?", (asset_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def insert_ticket(asset_id: str, issue: str, priority: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tickets (asset_id, issue, priority, status, created_at) VALUES (?, ?, ?, ?, ?)",
        (asset_id, issue, priority, "open", datetime.datetime.now().isoformat())
    )
    conn.commit()
    ticket_id = cur.lastrowid
    conn.close()
    return ticket_id