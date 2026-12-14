"""Smoke-check SQLite persistence, aggregates, backup and legacy mapping."""

import json
import sqlite3
import tempfile
from pathlib import Path

from app.core.database import Database
from app.core.statistics import StatisticsService
from app.core.curriculum import load_curriculum


with tempfile.TemporaryDirectory(dir="database") as temporary:
    root = Path(temporary)
    db = Database(root / "test.sqlite3")
    history = db.legacy_history()
    assert len(history) == 7
    assert sum(item["status"] == "Completed" for item in history) == 6
    assert history[-1]["status"] == "In Progress"

    db.touch_lesson(1, "Theory")
    db.update_lesson_flags(1, theory=True)
    db.record_practice(1, "L1-P1", True)
    db.update_lesson_flags(1, practice=True)
    db.record_practice(1, "L1-P2", False)
    db.record_quiz(1, 4, 5)
    db.update_lesson_flags(1, quiz=True)
    assert db.lesson(1)["status"] == "Completed"
    db.save_file(1, "main.cpp", "int main() { return 0; }")
    db.save_note(1, "Sinov qaydi")
    assert db.note(1) == "Sinov qaydi"
    assert db.toggle_bookmark(1) is True
    db.add_study_seconds(120, 1)

    stats = StatisticsService(db, load_curriculum()).snapshot()
    assert stats["completed"] == 1
    assert stats["quiz_count"] == 1 and stats["quiz_average"] == 80
    assert stats["practice_solved"] == 1
    assert stats["practice_wrong"] == 1
    assert stats["practice_total"] == 325
    assert stats["total_seconds"] == 120
    assert stats["active_days"] == 1

    backup = db.export_backup(root / "backup.sqlite3")
    connection = sqlite3.connect(backup)
    try:
        assert connection.execute("SELECT COUNT(*) FROM lesson_progress").fetchone()[0] == 1
    finally:
        connection.close()
    exported = db.export_json(root / "export.json")
    assert json.loads(exported.read_text(encoding="utf-8"))["lesson_progress"][0]["status"] == "Completed"

    db.map_legacy_progress({1: 1, 2: 6, 3: 12, 4: 15, 5: 19, 6: 24, 7: 30})
    assert db.lesson(30)["status"] == "In Progress"
    assert db.get_setting("legacy_mode") == "mapped"

    db.restart_course()
    assert db.lesson(1)["status"] == "Not Started"
    assert len(db.legacy_history()) == 7

print("SQLite persistence, statistics, backup/export and legacy mapping: OK")
