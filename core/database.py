"""SQLite storage. Defaults to a per-user data folder outside the source tree."""
import os
import sqlite3
from pathlib import Path


def default_database_path():
    root = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "GradePoint"
    root.mkdir(parents=True, exist_ok=True)
    return root / "gradepoint.db"


class Database:
    def __init__(self, path=None):
        self.path = str(path or default_database_path())
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self):
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS semesters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, term TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, semester_id INTEGER NOT NULL REFERENCES semesters(id) ON DELETE CASCADE,
                    name TEXT NOT NULL, credits REAL NOT NULL CHECK(credits > 0), grade TEXT NOT NULL
                );
            """)
            db.execute("INSERT OR IGNORE INTO settings VALUES ('student_name', 'Your name')")
            db.execute("INSERT OR IGNORE INTO settings VALUES ('multiplier', '9.5')")
            db.execute("INSERT OR IGNORE INTO settings VALUES ('grading_scheme', 'O:10,A+:9,A:8,B+:7,B:6,C:5,P:4,F:0')")

    def get_setting(self, key, default=None):
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return row["value"] if row else default

    def set_setting(self, key, value):
        with self.connect() as db:
            db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))

    def get_grading_scheme(self):
        raw = self.get_setting("grading_scheme", "O:10,A+:9,A:8,B+:7,B:6,C:5,P:4,F:0")
        return {item.split(":", 1)[0]: float(item.split(":", 1)[1]) for item in raw.split(",") if ":" in item}

    def save_grading_scheme(self, scheme):
        self.set_setting("grading_scheme", ",".join(f"{grade}:{points:g}" for grade, points in scheme.items()))

    def list_semesters(self):
        with self.connect() as db:
            semesters = [dict(row) for row in db.execute("SELECT * FROM semesters ORDER BY id")]
            for semester in semesters:
                semester["subjects"] = [dict(row) for row in db.execute("SELECT * FROM subjects WHERE semester_id=? ORDER BY id", (semester["id"],))]
            return semesters

    def add_semester(self, name, term=""):
        with self.connect() as db:
            cur = db.execute("INSERT INTO semesters(name,term) VALUES(?,?)", (name.strip(), term.strip()))
            return cur.lastrowid

    def update_semester(self, semester_id, name, term=""):
        with self.connect() as db:
            db.execute("UPDATE semesters SET name=?, term=? WHERE id=?", (name.strip(), term.strip(), semester_id))

    def delete_semester(self, semester_id):
        with self.connect() as db:
            db.execute("DELETE FROM semesters WHERE id=?", (semester_id,))

    def add_subject(self, semester_id, name, credits, grade):
        with self.connect() as db:
            cur = db.execute("INSERT INTO subjects(semester_id,name,credits,grade) VALUES(?,?,?,?)", (semester_id, name, credits, grade))
            return cur.lastrowid

    def update_subject(self, subject_id, name, credits, grade):
        with self.connect() as db:
            db.execute("UPDATE subjects SET name=?,credits=?,grade=? WHERE id=?", (name, credits, grade, subject_id))

    def delete_subject(self, subject_id):
        with self.connect() as db:
            db.execute("DELETE FROM subjects WHERE id=?", (subject_id,))

    def reset(self):
        with self.connect() as db:
            db.execute("DELETE FROM subjects")
            db.execute("DELETE FROM semesters")

    def load_demo(self):
        self.reset()
        records = [("Semester 1", "Year 1 · Fall", [("Mathematics I",4,"A"),("Programming Fundamentals",4,"A+"),("Physics",3,"B+"),("Communication Skills",2,"A")]),
                   ("Semester 2", "Year 1 · Spring", [("Data Structures",4,"A+"),("Digital Logic",3,"B+"),("Engineering Drawing",2,"A"),("Environmental Science",2,"F")]),
                   ("Semester 3", "Year 2 · Fall", [("Database Systems",4,"A"),("Operating Systems",4,"B+"),("Probability",3,"A+"),("Professional Ethics",2,"A")])]
        for name, term, subjects in records:
            sid = self.add_semester(name, term)
            for subject, credits, grade in subjects:
                self.add_subject(sid, subject, credits, grade)
