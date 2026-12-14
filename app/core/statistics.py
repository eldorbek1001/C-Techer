from __future__ import annotations

from datetime import date, timedelta

from .database import Database


class StatisticsService:
    def __init__(self, database: Database, lessons: list[dict]):
        self.db = database
        self.lessons = lessons

    def snapshot(self) -> dict:
        with self.db.connect() as conn:
            progress = {int(r["lesson_id"]): dict(r) for r in conn.execute("SELECT * FROM lesson_progress")}
            quiz = conn.execute("SELECT COUNT(*) n, AVG(100.0*score/NULLIF(total,0)) avg, MAX(100.0*score/NULLIF(total,0)) high, MIN(100.0*score/NULLIF(total,0)) low FROM quiz_results").fetchone()
            practice = conn.execute("SELECT COUNT(*) attempted, SUM(solved) solved, SUM(attempts) attempts, SUM(wrong_attempts) wrong FROM practice_attempts").fetchone()
            all_seconds = conn.execute("SELECT COALESCE(SUM(seconds),0) FROM daily_activity").fetchone()[0]
        done = sum(row["status"] == "Completed" for row in progress.values())
        started = sum(row["status"] == "In Progress" for row in progress.values())
        module_progress = []
        for module_id in range(1, 13):
            group = [lesson for lesson in self.lessons if lesson["module_id"] == module_id]
            complete = sum(progress.get(lesson["id"], {}).get("status") == "Completed" for lesson in group)
            module_progress.append({"name": group[0]["module_uz"], "count": len(group),
                                    "done": complete, "percent": round(100 * complete / len(group))})
        today = date.today()
        start_week = today - timedelta(days=today.weekday())
        start_month = today.replace(day=1)
        with self.db.connect() as conn:
            activity = {r["day"]: r["seconds"] for r in conn.execute("SELECT day,seconds FROM daily_activity")}
            today_seconds = activity.get(today.isoformat(), 0)
            week_seconds = sum(value for key, value in activity.items() if key >= start_week.isoformat())
            month_seconds = sum(value for key, value in activity.items() if key >= start_month.isoformat())
            quizzes_by_module = {}
            for module_id in range(1, 13):
                ids = [lesson["id"] for lesson in self.lessons if lesson["module_id"] == module_id]
                placeholders = ",".join("?" for _ in ids)
                row = conn.execute(f"SELECT AVG(100.0*score/NULLIF(total,0)) FROM quiz_results WHERE lesson_id IN ({placeholders})", ids).fetchone()
                quizzes_by_module[module_id] = round(row[0]) if row[0] is not None else None
        days = sorted(day for day, seconds in activity.items() if seconds > 0)
        active = set(days)
        streak = 0
        cursor = today if today.isoformat() in active else today - timedelta(days=1)
        while cursor.isoformat() in active:
            streak += 1
            cursor -= timedelta(days=1)
        longest = 0
        run = 0
        previous = None
        for day_text in days:
            current = date.fromisoformat(day_text)
            run = run + 1 if previous and current == previous + timedelta(days=1) else 1
            longest = max(longest, run)
            previous = current
        calendar_start = today - timedelta(days=363)
        calendar = [{"day": (calendar_start + timedelta(days=i)).isoformat(),
                     "seconds": activity.get((calendar_start + timedelta(days=i)).isoformat(), 0)} for i in range(364)]
        last = sorted(((row.get("last_opened") or "", lid) for lid, row in progress.items()), reverse=True)
        last_opened = last[0][1] if last and last[0][0] else None
        return {
            "total": len(self.lessons), "completed": done, "in_progress": started,
            "remaining": len(self.lessons) - done, "percent": round(100 * done / len(self.lessons)),
            "module_progress": module_progress, "today_seconds": today_seconds,
            "week_seconds": week_seconds, "month_seconds": month_seconds,
            "total_seconds": all_seconds, "daily_goal_minutes": int(self.db.get_setting("daily_goal_minutes", "30")),
            "practice_total": sum(len(lesson["practice"]) for lesson in self.lessons),
            "practice_attempted": practice["attempted"] or 0, "practice_solved": practice["solved"] or 0,
            "practice_attempts": practice["attempts"] or 0, "quiz_count": quiz["n"] or 0,
            "practice_wrong": practice["wrong"] or 0,
            "practice_reattempts": max(0, (practice["attempts"] or 0) - (practice["attempted"] or 0)),
            "quiz_average": round(quiz["avg"]) if quiz["avg"] is not None else None,
            "quiz_high": round(quiz["high"]) if quiz["high"] is not None else None,
            "quiz_low": round(quiz["low"]) if quiz["low"] is not None else None,
            "quiz_by_module": quizzes_by_module, "current_streak": streak, "longest_streak": longest,
            "active_days": len(days), "calendar": calendar, "last_opened": last_opened,
        }

