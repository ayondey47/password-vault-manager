import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path("data/vault.db")

CATEGORIES = ["Social", "Finance", "Work", "Shopping", "Email", "Developer", "Other"]


def _connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


@contextmanager
def get_conn(db_path: Path = DB_PATH):
    conn = _connect(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS vault_meta (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT NOT NULL,
                username     TEXT NOT NULL,
                password_enc TEXT NOT NULL,
                url          TEXT DEFAULT '',
                category     TEXT DEFAULT 'Other',
                notes_enc    TEXT DEFAULT '',
                created_at   TEXT NOT NULL,
                updated_at   TEXT NOT NULL,
                last_used    TEXT
            )
        """)


def vault_initialized(db_path: Path = DB_PATH) -> bool:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT value FROM vault_meta WHERE key='salt'").fetchone()
    return row is not None


def setup_vault(salt_hex: str, verifier: str, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("INSERT OR REPLACE INTO vault_meta VALUES ('salt', ?)", (salt_hex,))
        conn.execute("INSERT OR REPLACE INTO vault_meta VALUES ('verifier', ?)", (verifier,))


def get_vault_meta(db_path: Path = DB_PATH) -> dict:
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT key, value FROM vault_meta").fetchall()
    return {r["key"]: r["value"] for r in rows}


def add_entry(title: str, username: str, password_enc: str, url: str = "",
              category: str = "Other", notes_enc: str = "",
              db_path: Path = DB_PATH) -> int:
    now = datetime.now().isoformat()
    with get_conn(db_path) as conn:
        cur = conn.execute("""
            INSERT INTO entries (title, username, password_enc, url, category, notes_enc, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, username, password_enc, url, category, notes_enc, now, now))
        return cur.lastrowid


def update_entry(entry_id: int, title: str, username: str, password_enc: str,
                 url: str, category: str, notes_enc: str,
                 db_path: Path = DB_PATH) -> None:
    now = datetime.now().isoformat()
    with get_conn(db_path) as conn:
        conn.execute("""
            UPDATE entries SET title=?, username=?, password_enc=?, url=?, category=?,
                               notes_enc=?, updated_at=?
            WHERE id=?
        """, (title, username, password_enc, url, category, notes_enc, now, entry_id))


def delete_entry(entry_id: int, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("DELETE FROM entries WHERE id=?", (entry_id,))


def touch_entry(entry_id: int, db_path: Path = DB_PATH) -> None:
    with get_conn(db_path) as conn:
        conn.execute("UPDATE entries SET last_used=? WHERE id=?",
                     (datetime.now().isoformat(), entry_id))


def get_all_entries(db_path: Path = DB_PATH) -> list[dict]:
    with get_conn(db_path) as conn:
        rows = conn.execute("SELECT * FROM entries ORDER BY title ASC").fetchall()
    return [dict(r) for r in rows]


def search_entries(query: str, db_path: Path = DB_PATH) -> list[dict]:
    q = f"%{query.lower()}%"
    with get_conn(db_path) as conn:
        rows = conn.execute("""
            SELECT * FROM entries
            WHERE lower(title) LIKE ? OR lower(username) LIKE ? OR lower(url) LIKE ?
            ORDER BY title ASC
        """, (q, q, q)).fetchall()
    return [dict(r) for r in rows]


def get_entry(entry_id: int, db_path: Path = DB_PATH) -> Optional[dict]:
    with get_conn(db_path) as conn:
        row = conn.execute("SELECT * FROM entries WHERE id=?", (entry_id,)).fetchone()
    return dict(row) if row else None
