import sqlite3, time
from config import DB_PATH, FORGET_HALF_LIFE_DAYS

class Memory:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.execute('''CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT, content TEXT, ts REAL, importance REAL DEFAULT 1.0)''')
        self.conn.commit()
    def add(self, role, content, importance=1.0):
        self.conn.execute('INSERT INTO memories (role, content, ts, importance) VALUES (?,?,?,?)',
                          (role, content, time.time(), importance))
        self.conn.commit()
    def _weight(self, ts, importance):
        age_days = (time.time() - ts) / 86400
        return importance * (0.5 ** (age_days / FORGET_HALF_LIFE_DAYS))
    def recall(self, limit=12):
        rows = self.conn.execute('SELECT role, content, ts, importance FROM memories ORDER BY ts DESC LIMIT 200').fetchall()
        scored = [(self._weight(ts, imp), role, content, ts) for role, content, ts, imp in rows]
        scored.sort(key=lambda x: x[0], reverse=True)
        top = scored[:limit]
        top.sort(key=lambda x: x[3])
        return [{'role': r, 'content': c} for _, r, c, _ in top]
