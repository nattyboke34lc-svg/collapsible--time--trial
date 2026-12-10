"""Small SQLite persistence layer; all data stays on this device."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "company_os.sqlite3"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class Store:
    def __init__(self, path=DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def init_db(self):
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
              department TEXT NOT NULL DEFAULT 'ceo',
              status TEXT NOT NULL DEFAULT 'pending',
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS memory (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              category TEXT NOT NULL, content TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              actor TEXT NOT NULL, action TEXT NOT NULL,
              details TEXT NOT NULL, created_at TEXT NOT NULL
            );
            """)

    def add_task(self, title, description="", department="ceo"):
        stamp = now()
        with self.connect() as db:
            cur = db.execute("INSERT INTO tasks(title,description,department,created_at,updated_at) VALUES(?,?,?,?,?)",
                             (title.strip(), description.strip(), department, stamp, stamp))
            task_id = cur.lastrowid
        self.log("human", "task_created", {"task_id": task_id, "title": title, "department": department})
        return self.get_task(task_id)

    def get_task(self, task_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        return dict(row) if row else None

    def tasks(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM tasks ORDER BY id DESC")]

    def set_task(self, task_id, status):
        with self.connect() as db:
            db.execute("UPDATE tasks SET status=?, updated_at=? WHERE id=?", (status, now(), task_id))

    def remember(self, category, content):
        with self.connect() as db:
            db.execute("INSERT INTO memory(category,content,created_at) VALUES(?,?,?)",
                       (category, json.dumps(content, ensure_ascii=False), now()))

    def memories(self, limit=30):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM memory ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

    def log(self, actor, action, details):
        with self.connect() as db:
            db.execute("INSERT INTO audit(actor,action,details,created_at) VALUES(?,?,?,?)",
                       (actor, action, json.dumps(details, ensure_ascii=False), now()))

    def audit(self, limit=50):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]
