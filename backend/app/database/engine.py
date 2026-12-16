import sqlite3
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "nexora.db"


class DatabaseManager:

    def __init__(self):
        self.initialize_database()

    def get_connection(self):
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):
        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    result_count INTEGER DEFAULT 0,
                    cache_hit INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event TEXT NOT NULL,
                    details TEXT,
                    created_at TEXT NOT NULL
                )
            """)

    def save_search(self, query, result_count, cache_hit):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO search_history
                (query, result_count, cache_hit, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                query,
                result_count,
                int(cache_hit),
                datetime.now(timezone.utc).isoformat()
            ))

    def save_log(self, event, details=""):
        with self.get_connection() as connection:
            connection.execute("""
                INSERT INTO system_logs
                (event, details, created_at)
                VALUES (?, ?, ?)
            """, (
                event,
                details,
                datetime.now(timezone.utc).isoformat()
            ))

    def get_search_history(self, limit=20):
        with self.get_connection() as connection:
            rows = connection.execute("""
                SELECT * FROM search_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in rows]

    def get_database_stats(self):
        with self.get_connection() as connection:
            searches = connection.execute(
                "SELECT COUNT(*) FROM search_history"
            ).fetchone()[0]

            logs = connection.execute(
                "SELECT COUNT(*) FROM system_logs"
            ).fetchone()[0]

            return {
                "database": DATABASE_PATH.name,
                "search_history_entries": searches,
                "system_log_entries": logs
            }


database = DatabaseManager()