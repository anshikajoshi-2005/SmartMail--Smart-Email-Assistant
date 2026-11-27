"""Persistent ticket storage (SQLite). Replaces ticket_counter.txt."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "tickets.db"
TICKET_OFFSET = 1001  # first new ticket is TKT-1002, continuing the old counter


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(_connect()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS tickets (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   ticket_id TEXT UNIQUE,
                   sender TEXT NOT NULL DEFAULT '',
                   summary TEXT NOT NULL,
                   priority TEXT NOT NULL,
                   created_at TEXT NOT NULL
               )"""
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tickets_sender ON tickets(sender)")


def create_ticket(sender: str, summary: str, priority: str) -> str:
    """Insert a ticket and return its ID. The row ID and ticket number are assigned in one transaction."""
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect()) as conn, conn:
        cur = conn.execute(
            "INSERT INTO tickets (sender, summary, priority, created_at) VALUES (?, ?, ?, ?)",
            (sender.strip().lower(), summary, priority, created),
        )
        ticket_id = f"TKT-{cur.lastrowid + TICKET_OFFSET}"
        conn.execute("UPDATE tickets SET ticket_id = ? WHERE id = ?", (ticket_id, cur.lastrowid))
    return ticket_id


def search_history(sender: str, exclude_ticket_id: str | None = None, limit: int = 5):
    """Return the most recent earlier tickets from one sender, newest first."""
    if not sender.strip():
        return []

    sql = (
        "SELECT ticket_id, summary, priority, created_at FROM tickets "
        "WHERE sender = ? AND ticket_id IS NOT NULL"
    )
    params: list = [sender.strip().lower()]

    if exclude_ticket_id:
        sql += " AND ticket_id != ?"
        params.append(exclude_ticket_id)

    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with closing(_connect()) as conn:
        return conn.execute(sql, params).fetchall()