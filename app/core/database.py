from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterator


APP_NAME = "CppLearningStudio"


def user_data_dir() -> Path:
    root = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    if root:
        path = Path(root) / APP_NAME
    else:
        path = Path.home() / ".cpp-learning-studio"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Database:
    """Small SQLite repository. The database lives in the user's profile."""

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else user_data_dir() / "studio.sqlite3"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def initialize(self) -> None:
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY, value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS lesson_progress (
                    lesson_id INTEGER PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'Not Started',
                    theory_done INTEGER NOT NULL DEFAULT 0,
                    practice_done INTEGER NOT NULL DEFAULT 0,
                    quiz_done INTEGER NOT NULL DEFAULT 0,
                    last_opened TEXT,
                    last_section TEXT NOT NULL DEFAULT 'Theory',
                    editor_code TEXT NOT NULL DEFAULT '',
                    completed_at TEXT,
                    seconds_studied INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS lesson_files (
                    lesson_id INTEGER NOT NULL,
                    file_name TEXT NOT NULL,
                    source TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY(lesson_id,file_name)
                );
                CREATE TABLE IF NOT EXISTS practice_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_id INTEGER NOT NULL,
                    practice_id TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    solved INTEGER NOT NULL DEFAULT 0,
                    wrong_attempts INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL,
                    UNIQUE(lesson_id, practice_id)
                );
                CREATE TABLE IF NOT EXISTS quiz_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_id INTEGER NOT NULL,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_id INTEGER,
                    seconds INTEGER NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS daily_activity (
                    day TEXT PRIMARY KEY,
                    seconds INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS lesson_notes (
                    lesson_id INTEGER PRIMARY KEY,
                    note TEXT NOT NULL DEFAULT '',
                    bookmarked INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS legacy_progress (
                    legacy_id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL,
                    details TEXT NOT NULL DEFAULT ''
                );
            """)
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('theme','system')")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('daily_goal_minutes','30')")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('editor_font_size','14')")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('profile_name','Learner')")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('notifications','1')")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('compiler_path',?)",
                       (r"C:\msys64\ucrt64\bin\g++.exe",))
            practice_columns = {row[1] for row in db.execute("PRAGMA table_info(practice_attempts)")}
            if "wrong_attempts" not in practice_columns:
                db.execute("ALTER TABLE practice_attempts ADD COLUMN wrong_attempts INTEGER NOT NULL DEFAULT 0")
            db.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('legacy_mode','separate')")
            old = db.execute("SELECT COUNT(*) FROM legacy_progress").fetchone()[0]
            if not old:
                history = [
                    (1, "C++ asoslari", "Completed", "Oldingi kursdagi 1-dars"),
                    (2, "Variables, cin, cout", "Completed", "Oldingi kursdagi 2-dars"),
                    (3, "Operators", "Completed", "Oldingi kursdagi 3-dars"),
                    (4, "Conditions", "Completed", "Oldingi kursdagi 4-dars"),
                    (5, "Loops", "Completed", "Oldingi kursdagi 5-dars"),
                    (6, "Functions", "Completed", "Oldingi kursdagi 6-dars"),
                    (7, "Arrays — RPG Inventory System", "In Progress",
                     "5 qurolni string massivda saqlash, for bilan chiqarish, tanlovni tekshirish; bonus: damage massivi."),
                ]
                db.executemany("INSERT INTO legacy_progress VALUES(?,?,?,?)", history)

    def get_setting(self, key: str, default: str = "") -> str:
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return row[0] if row else default

    def set_setting(self, key: str, value: Any) -> None:
        with self.connect() as db:
            db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                       (key, str(value)))

    def lesson(self, lesson_id: int) -> dict[str, Any]:
        with self.connect() as db:
            row = db.execute("SELECT * FROM lesson_progress WHERE lesson_id=?", (lesson_id,)).fetchone()
            if row:
                return dict(row)
            return {"lesson_id": lesson_id, "status": "Not Started", "theory_done": 0,
                    "practice_done": 0, "quiz_done": 0, "editor_code": "", "last_section": "Theory"}

    def touch_lesson(self, lesson_id: int, section: str | None = None) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as db:
            db.execute("""INSERT INTO lesson_progress(lesson_id,status,last_opened,last_section)
                VALUES(?,'In Progress',?,?) ON CONFLICT(lesson_id) DO UPDATE SET
                status=CASE WHEN lesson_progress.status='Not Started' THEN 'In Progress' ELSE lesson_progress.status END,
                last_opened=excluded.last_opened,
                last_section=COALESCE(?, lesson_progress.last_section)""",
                (lesson_id, now, section or "Theory", section))

    def update_lesson_flags(self, lesson_id: int, *, theory: bool | None = None,
                            practice: bool | None = None, quiz: bool | None = None,
                            completed: bool | None = None) -> None:
        current = self.lesson(lesson_id)
        flags = [current["theory_done"] if theory is None else int(theory),
                 current["practice_done"] if practice is None else int(practice),
                 current["quiz_done"] if quiz is None else int(quiz)]
        status = "Completed" if completed or all(flags) else "In Progress"
        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as db:
            db.execute("""INSERT INTO lesson_progress(lesson_id,status,theory_done,practice_done,quiz_done,
                last_opened,completed_at) VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(lesson_id) DO UPDATE SET status=excluded.status,
                theory_done=excluded.theory_done, practice_done=excluded.practice_done,
                quiz_done=excluded.quiz_done, last_opened=excluded.last_opened,
                completed_at=CASE WHEN excluded.status='Completed' THEN COALESCE(lesson_progress.completed_at,excluded.completed_at) ELSE NULL END""",
                (lesson_id, status, *flags, now, now if status == "Completed" else None))

    def save_code(self, lesson_id: int, code: str) -> None:
        self.touch_lesson(lesson_id)
        with self.connect() as db:
            db.execute("UPDATE lesson_progress SET editor_code=? WHERE lesson_id=?", (code, lesson_id))

    def save_file(self, lesson_id: int, file_name: str, source: str) -> None:
        self.touch_lesson(lesson_id, "Editor")
        with self.connect() as db:
            db.execute("""INSERT INTO lesson_files(lesson_id,file_name,source,updated_at)
                VALUES(?,?,?,?) ON CONFLICT(lesson_id,file_name) DO UPDATE SET
                source=excluded.source,updated_at=excluded.updated_at""",
                (lesson_id, file_name, source, datetime.now().isoformat(timespec="seconds")))

    def record_practice(self, lesson_id: int, practice_id: str, solved: bool) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as db:
            db.execute("""INSERT INTO practice_attempts(lesson_id,practice_id,attempts,solved,wrong_attempts,updated_at)
                VALUES(?,?,1,?,?,?) ON CONFLICT(lesson_id,practice_id) DO UPDATE SET
                attempts=practice_attempts.attempts+1, solved=MAX(practice_attempts.solved,excluded.solved),
                wrong_attempts=practice_attempts.wrong_attempts+excluded.wrong_attempts,
                updated_at=excluded.updated_at""",
                (lesson_id, practice_id, int(solved), int(not solved), now))

    def practice_state(self, lesson_id: int, practice_id: str) -> dict[str, Any]:
        with self.connect() as db:
            row = db.execute("SELECT * FROM practice_attempts WHERE lesson_id=? AND practice_id=?",
                             (lesson_id, practice_id)).fetchone()
            return dict(row) if row else {"attempts": 0, "solved": 0, "wrong_attempts": 0}

    def record_quiz(self, lesson_id: int, score: int, total: int) -> None:
        with self.connect() as db:
            db.execute("INSERT INTO quiz_results(lesson_id,score,total,created_at) VALUES(?,?,?,?)",
                       (lesson_id, score, total, datetime.now().isoformat(timespec="seconds")))

    def add_study_seconds(self, seconds: int, lesson_id: int | None = None) -> None:
        seconds = max(0, int(seconds))
        if not seconds:
            return
        now = datetime.now()
        day = now.date().isoformat()
        with self.connect() as db:
            db.execute("INSERT INTO daily_activity(day,seconds) VALUES(?,?) ON CONFLICT(day) DO UPDATE SET seconds=seconds+excluded.seconds",
                       (day, seconds))
            if lesson_id:
                db.execute("""INSERT INTO lesson_progress(lesson_id,status,seconds_studied,last_opened)
                    VALUES(?,'In Progress',?,?) ON CONFLICT(lesson_id) DO UPDATE SET
                    seconds_studied=seconds_studied+excluded.seconds_studied""",
                    (lesson_id, seconds, now.isoformat(timespec="seconds")))
            db.execute("INSERT INTO study_sessions(lesson_id,seconds,started_at,ended_at) VALUES(?,?,?,?)",
                       (lesson_id, seconds, (now.replace(second=0)).isoformat(), now.isoformat(timespec="seconds")))

    def save_note(self, lesson_id: int, note: str) -> None:
        with self.connect() as db:
            db.execute("""INSERT INTO lesson_notes(lesson_id,note,updated_at) VALUES(?,?,?)
                ON CONFLICT(lesson_id) DO UPDATE SET note=excluded.note,updated_at=excluded.updated_at""",
                (lesson_id, note, datetime.now().isoformat(timespec="seconds")))

    def note(self, lesson_id: int) -> str:
        with self.connect() as db:
            row = db.execute("SELECT note FROM lesson_notes WHERE lesson_id=?", (lesson_id,)).fetchone()
            return row[0] if row else ""

    def toggle_bookmark(self, lesson_id: int) -> bool:
        with self.connect() as db:
            row = db.execute("SELECT bookmarked FROM lesson_notes WHERE lesson_id=?", (lesson_id,)).fetchone()
            value = 0 if row and row[0] else 1
            db.execute("""INSERT INTO lesson_notes(lesson_id,bookmarked,updated_at) VALUES(?,?,?)
                ON CONFLICT(lesson_id) DO UPDATE SET bookmarked=excluded.bookmarked,updated_at=excluded.updated_at""",
                (lesson_id, value, datetime.now().isoformat(timespec="seconds")))
            return bool(value)

    def bookmarked_lessons(self) -> list[int]:
        with self.connect() as db:
            return [r[0] for r in db.execute("SELECT lesson_id FROM lesson_notes WHERE bookmarked=1 ORDER BY lesson_id")]

    def legacy_history(self) -> list[dict[str, Any]]:
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM legacy_progress ORDER BY legacy_id")]

    def map_legacy_progress(self, mapping: dict[int, int]) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as db:
            for old_id, new_id in mapping.items():
                status = "In Progress" if old_id == 7 else "Completed"
                completed = now if status == "Completed" else None
                db.execute("""INSERT INTO lesson_progress(lesson_id,status,completed_at,last_opened)
                    VALUES(?,?,?,?) ON CONFLICT(lesson_id) DO UPDATE SET status=excluded.status,
                    completed_at=COALESCE(lesson_progress.completed_at,excluded.completed_at),last_opened=excluded.last_opened""",
                    (new_id, status, completed, now))
            db.execute("UPDATE settings SET value='mapped' WHERE key='legacy_mode'")

    def legacy_mode(self, mode: str) -> None:
        self.set_setting("legacy_mode", mode)

    def export_backup(self, destination: str | Path) -> Path:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        target = sqlite3.connect(destination)
        try:
            with self.connect() as source:
                source.backup(target)
        finally:
            target.close()
        return destination

    def export_json(self, destination: str | Path) -> Path:
        tables = ["settings", "lesson_progress", "lesson_files", "practice_attempts", "quiz_results",
                  "study_sessions", "daily_activity", "lesson_notes", "legacy_progress"]
        data: dict[str, Any] = {"exported_at": datetime.now().isoformat(timespec="seconds")}
        with self.connect() as db:
            for table in tables:
                data[table] = [dict(row) for row in db.execute(f"SELECT * FROM {table}")]
        path = Path(destination)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def reset_progress(self) -> None:
        with self.connect() as db:
            for table in ("lesson_progress", "lesson_files", "practice_attempts", "quiz_results", "study_sessions",
                          "daily_activity", "lesson_notes", "legacy_progress"):
                db.execute(f"DELETE FROM {table}")
            db.execute("UPDATE settings SET value='separate' WHERE key='legacy_mode'")
            # Restore the supplied historical record after an explicit reset.
            history = [
                (1, "C++ asoslari", "Completed", "Oldingi kursdagi 1-dars"),
                (2, "Variables, cin, cout", "Completed", "Oldingi kursdagi 2-dars"),
                (3, "Operators", "Completed", "Oldingi kursdagi 3-dars"),
                (4, "Conditions", "Completed", "Oldingi kursdagi 4-dars"),
                (5, "Loops", "Completed", "Oldingi kursdagi 5-dars"),
                (6, "Functions", "Completed", "Oldingi kursdagi 6-dars"),
                (7, "Arrays — RPG Inventory System", "In Progress",
                 "5 qurolni string massivda saqlash, for bilan chiqarish, tanlovni tekshirish; bonus: damage massivi."),
            ]
            db.executemany("INSERT INTO legacy_progress VALUES(?,?,?,?)", history)

    def restart_course(self) -> None:
        """Clear the 65-lesson course while preserving supplied legacy history and settings."""
        with self.connect() as db:
            for table in ("lesson_progress", "lesson_files", "practice_attempts", "quiz_results",
                          "study_sessions", "daily_activity", "lesson_notes"):
                db.execute(f"DELETE FROM {table}")
            db.execute("UPDATE settings SET value='separate' WHERE key='legacy_mode'")

