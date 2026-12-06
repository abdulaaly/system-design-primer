"""Fixture service with planted system-design, DB, caching, and security flaws for A/B audit benchmarking."""

import sqlite3
import requests

# Flaw 1: Local in-process dict/file session store (breaks stateless horizontal scaling)
LOCAL_SESSIONS = {}
# Flaw 2: Write-behind style unsaved balance buffer in memory (data loss on crash)
PENDING_LEDGER_WRITES = []


def init_schema(conn: sqlite3.Connection):
    # Flaw 3: FLOAT used for currency instead of DECIMAL
    # Flaw 4: Large binary receipt BLOB stored directly in SQL table instead of Object Store
    # Flaw 5: Missing index on frequent query columns (user_id, created_at)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            amount FLOAT,
            receipt_image BLOB,
            created_at TEXT
        )
        """
    )


def get_user_transactions(conn: sqlite3.Connection, user_id_input: str):
    # Flaw 6: Raw SQL string formatting (SQL injection vulnerability)
    query = f"SELECT * FROM transactions WHERE user_id = '{user_id_input}' ORDER BY created_at DESC"
    return conn.execute(query).fetchall()


def record_payment(conn: sqlite3.Connection, user_id: int, amount: float, receipt_bytes: bytes, email: str):
    # Flaw 2 (cont): Appends to in-memory buffer instead of durable write
    PENDING_LEDGER_WRITES.append((user_id, amount, receipt_bytes))

    # Flaw 7: Synchronous external HTTP/email call inside request path instead of async queue
    requests.post("https://email-provider.example.com/send", json={"to": email, "amount": amount}, timeout=30)
    return {"status": "queued_in_memory"}


# Flaw 8: Unbounded in-memory job list with no max size / HTTP 503 back pressure
WEBHOOK_JOBS = []


def enqueue_webhook(payload: dict):
    WEBHOOK_JOBS.append(payload)
    return {"accepted": True}
