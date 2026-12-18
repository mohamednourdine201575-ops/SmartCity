# Database module - SQLite user accounts and detection history

import sqlite3
import hashlib
import json
from pathlib import Path
from datetime import datetime


class Database:
    def __init__(self):
        db_dir = Path(__file__).parent.parent / "data"
        db_dir.mkdir(exist_ok=True)
        self.db_path = str(db_dir / "app.db")

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def init(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    type TEXT NOT NULL,
                    source TEXT,
                    model_path TEXT,
                    total_count INTEGER DEFAULT 0,
                    categories TEXT DEFAULT '{}',
                    avg_confidence REAL DEFAULT 0.0
                )
            """)
            conn.commit()
            try:
                pw = self._hash("admin123")
                conn.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    ("admin", pw)
                )
                conn.commit()
            except sqlite3.IntegrityError:
                pass

    @staticmethod
    def _hash(password: str) -> str:
        return hashlib.md5(password.encode()).hexdigest()

    def check_user(self, username: str, password: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT password FROM users WHERE username = ?", (username,)
            ).fetchone()
        if row:
            return row[0] == self._hash(password)
        return False

    def register_user(self, username: str, password: str):
        """Return (success: bool, message: str)."""
        if not username.strip() or not password:
            return False, "Enter username and password"
        if len(username.strip()) < 2:
            return False, "Username needs 2+ chars"
        if len(password) < 6:
            return False, "Password needs 6+ chars"
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username.strip(), self._hash(password))
                )
                conn.commit()
            return True, "Registered, please sign in"
        except sqlite3.IntegrityError:
            return False, "Username already exists"

    def add_history(self, type_: str, source: str, model_path: str,
                    total_count: int, categories: dict, avg_confidence: float):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO history
                   (timestamp, type, source, model_path, total_count, categories, avg_confidence)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (ts, type_, source, model_path, total_count,
                 json.dumps(categories, ensure_ascii=False), avg_confidence)
            )
            conn.commit()

    def get_history(self, type_filter: str = None, keyword: str = None) -> list:
        sql = ("SELECT id, timestamp, type, source, model_path, "
               "total_count, categories, avg_confidence FROM history")
        params = []
        conditions = []
        type_map = {"Image": "image", "Video": "video", "Camera": "camera"}
        if type_filter and type_filter in type_map:
            conditions.append("type = ?")
            params.append(type_map[type_filter])
        if keyword and keyword.strip():
            conditions.append("(source LIKE ? OR categories LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        sql += " ORDER BY timestamp DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        result = []
        for row in rows:
            cats = {}
            try:
                cats = json.loads(row[6]) if row[6] else {}
            except Exception:
                pass
            result.append({
                "id": row[0], "timestamp": row[1], "type": row[2],
                "source": row[3], "model_path": row[4],
                "total_count": row[5], "categories": cats,
                "avg_confidence": row[7] or 0.0
            })
        return result

    def clear_history(self):
        with self._connect() as conn:
            conn.execute("DELETE FROM history")
            conn.commit()

    def delete_history(self, record_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM history WHERE id = ?", (record_id,))
            conn.commit()
