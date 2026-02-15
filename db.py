import sqlite3
import time
from typing import List, Dict, Optional


class DB:
    def __init__(self, path: str = "chat.db"):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
            """
        )
        self.conn.commit()

    def save_message(self, sender: str, content: str, timestamp: Optional[float] = None) -> int:
        if timestamp is None:
            timestamp = time.time()
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO messages (sender, content, timestamp) VALUES (?, ?, ?)",
            (sender, content, timestamp),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_messages(self, limit: int = 100, since_id: int = 0) -> List[Dict]:
        cur = self.conn.cursor()
        if since_id:
            cur.execute(
                "SELECT * FROM messages WHERE id > ? ORDER BY id ASC LIMIT ?", (since_id, limit)
            )
            rows = cur.fetchall()
            return [dict(r) for r in rows]
        # return newest messages but in chronological order
        cur.execute("SELECT * FROM messages ORDER BY id DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        rows = list(reversed(rows))
        return [dict(r) for r in rows]

    def get_message(self, id: int) -> Optional[Dict]:
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM messages WHERE id = ?", (id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def clear(self) -> None:
        cur = self.conn.cursor()
        cur.execute("DELETE FROM messages")
        self.conn.commit()
        cur.execute("VACUUM")

    def close(self) -> None:
        self.conn.close()
