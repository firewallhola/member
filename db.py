cat > db.py << 'EOF'
import sqlite3
import os
from datetime import datetime

DB_PATH = os.environ.get("DATABASE_PATH", "member_site.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS visitors (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()

def create_visitor(visitor_id, name, address):
    now = datetime.utcnow().isoformat()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO visitors (id, name, address, status, created_at, updated_at) "
            "VALUES (?, ?, ?, 'pending', ?, ?)",
            (visitor_id, name, address, now, now),
        )
        conn.commit()

def get_status(visitor_id):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT status FROM visitors WHERE id = ?", (visitor_id,)
        ).fetchone()
        return row["status"] if row else None

def set_status(visitor_id, status):
    now = datetime.utcnow().isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE visitors SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, visitor_id),
        )
        conn.commit()
        return cur.rowcount > 0
EOF