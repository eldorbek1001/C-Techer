from __future__ import annotations

import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QMainWindow, QMessageBox, QPushButton, QStackedWidget,
                               QStyle, QSystemTrayIcon, QVBoxLayout, QWidget)

from app.core.database import Database
from app.core.curriculum import load_curriculum
from app.core.statistics import StatisticsService
from app.ui.pages import (DashboardPage, LegacyPracticePage, LessonPage, LessonsPage,
                          NotesPage, PracticePage, ProjectsPage, QuizPage, RoadmapPage,
                          SettingsPage, StatisticsPage)


APP_DIR = Path(__file__).resolve().parents[1]


class MainWindow(QMainWindow):
    NAV_ITEMS = [
        ("⌂", "Dashboard", "dashboard"),
        ("◫", "Learning Roadmap", "roadmap"),
        ("▤", "All Lessons", "lessons"),
        ("✎", "Practice Zone", "practice"),
        ("✓", "Quizzes", "quizzes"),
        ("▥", "Statistics", "statistics"),
        ("▣", "My Projects", "projects"),
        ("☆", "Notes & Bookmarks", "notes"),
        ("⚙", "Settings", "settings"),
    ]

    def __init__(self, database: Database | None = None):
        super().__init__()
        self.db = database or Database()
        self.lessons = load_curriculum()
        self.stats = StatisticsService(self.db, self.lessons)
        self.session_last_flush = time.monotonic()
        self.lesson_for_session = None
        self.setWindowTitle("C++ Learning Studio")
        self.setMinimumSize(1040, 680)
        self.resize(1440, 920)
        self.build_shell()
        self.build_pages()
        self.apply_theme(self.db.get_setting("theme", "system"))
        self.tray = QSystemTrayIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon), self)
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.setToolTip("C++ Learning Studio")
            self.tray.show()
        self.study_timer = QTimer(self)
        self.study_timer.setInterval(60_000)
        self.study_timer.timeout.connect(self.flush_study_time)
        self.study_timer.start()
        self.reminder_timer = QTimer(self)
        self.reminder_timer.setInterval(60_000)
        self.reminder_timer.timeout.connect(self.check_daily_reminder)
        self.reminder_timer.start()
        self.navigate("dashboard")

    def build_shell(self):
        central = QWidget()
        self.setCentralWidget(central)
        shell = QHBoxLayout(central)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(224)
        nav_layout = QVBoxLayout(self.sidebar)
        nav_layout.setContentsMargins(15, 22, 15, 18)
        nav_layout.setSpacing(8)
        brand = QHBoxLayout()
        mark = QLabel("C++")
        mark.setObjectName("brandMark")
        brand.addWidget(mark)
        brand_title = QLabel("Learning Studio")
        brand_title.setObjectName("brandTitle")
        brand.addWidget(brand_title)
        brand.addStretch()
        nav_layout.addLayout(brand)
        nav_layout.addWidget(QLabel("OFFLINE LEARNING"))
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons = {}
        for icon, label, key in self.NAV_ITEMS:
            btn = QPushButton(f"{icon}    {label}")
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _checked=False, page=key: self.navigate(page))
            self.nav_group.addButton(btn)
            self.nav_buttons[key] = btn
            nav_layout.addWidget(btn)
        nav_layout.addStretch()
        version = QLabel("C++17 · Lokal SQLite")
        version.setObjectName("muted")
        nav_layout.addWidget(version)
        shell.addWidget(self.sidebar)

        main = QWidget()
        main_layout = QVBoxLayout(main)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        self.topbar = QFrame()
        self.topbar.setObjectName("topbar")
        top = QHBoxLayout(self.topbar)
        top.setContentsMargins(26, 12, 26, 12)
        self.page_heading = QLabel("Dashboard")
        self.page_heading.setObjectName("topTitle")
        top.addWidget(self.page_heading)
        top.addStretch()
        self.global_search = QLineEdit()
        self.global_search.setPlaceholderText("Darslarni qidirish  ·  Ctrl+K")
        self.global_search.setFixedWidth(310)
        self.global_search.returnPressed.connect(self.search_lessons)
        top.addWidget(self.global_search)
        self.theme_button = QPushButton("◐  Tema")
        self.theme_button.clicked.connect(self.toggle_theme)
        top.addWidget(self.theme_button)
        settings_button = QPushButton("⚙")
        settings_button.setToolTip("Settings")
        settings_button.clicked.connect(lambda: self.navigate("settings"))
        top.addWidget(settings_button)
        main_layout.addWidget(self.topbar)
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack, 1)
        shell.addWidget(main, 1)
        self.page_map = {}

    def build_pages(self):
        self.dashboard = DashboardPage(self.db, self.lessons, self.stats, self.open_legacy,
                                       self.open_lesson, self.map_legacy, self.start_fresh)
        self.roadmap = RoadmapPage(self.db, self.lessons, self.open_lesson)
        self.all_lessons = LessonsPage(self.db, self.lessons, self.open_lesson)
        self.practice = PracticePage(self.db, self.lessons, self.open_lesson)
        self.quizzes = QuizPage(self.db, self.lessons)
        self.statistics = StatisticsPage(self.db, self.stats)
        self.projects = ProjectsPage(self.lessons, self.open_lesson)
        self.notes = NotesPage(self.db, self.lessons, self.open_lesson)
        self.settings_page = SettingsPage(self.db, self.apply_theme, self.reset_progress, self.apply_editor_settings)
        self.lesson_page = LessonPage(self.db, self.lessons, self.compiler_path,
                                      self.run_warning, self.refresh_all)
        self.legacy_page = LegacyPracticePage(self.db, self.run_warning, self.compiler_path)
        pages = [
            ("dashboard", self.dashboard, "Dashboard"),
            ("roadmap", self.roadmap, "Learning Roadmap"),
            ("lessons", self.all_lessons, "All Lessons"),
            ("practice", self.practice, "Practice Zone"),
            ("quizzes", self.quizzes, "Quizzes"),
            ("statistics", self.statistics, "Statistics"),
            ("projects", self.projects, "My Projects"),
            ("notes", self.notes, "Notes & Bookmarks"),
            ("settings", self.settings_page, "Settings"),
            ("lesson", self.lesson_page, "Lesson"),
            ("legacy", self.legacy_page, "Old Lesson 7"),
        ]
        for key, page, label in pages:
            self.page_map[key] = (self.stack.addWidget(page), label)

    def navigate(self, key):
        if key not in self.page_map:
            return
        index, label = self.page_map[key]
        self.stack.setCurrentIndex(index)
        self.page_heading.setText(label)
        if key in self.nav_buttons:
            self.nav_buttons[key].setChecked(True)
        refresh = getattr(self.stack.currentWidget(), "refresh", None)
        if callable(refresh):
            try:
                refresh()
            except TypeError:
                pass

    def open_lesson(self, lesson_id):
        self.lesson_page.set_lesson(int(lesson_id))
        self.navigate("lesson")
        self.lesson_for_session = int(lesson_id)

    def open_legacy(self):
        self.navigate("legacy")
        self.lesson_for_session = None

    def search_lessons(self):
        self.navigate("lessons")
        self.all_lessons.search.setText(self.global_search.text().strip())
        self.all_lessons.refresh()

    def toggle_theme(self):
        current = self.effective_theme()
        self.apply_theme("light" if current == "dark" else "dark")
        value = "light" if current == "dark" else "dark"
        self.db.set_setting("theme", value)
        self.settings_page.theme.setCurrentIndex(self.settings_page.theme.findData(value))

    def effective_theme(self, preference=None):
        preference = preference or self.db.get_setting("theme", "system")
        if preference in ("dark", "light"):
            return preference
        try:
            scheme = QApplication.styleHints().colorScheme()
            return "dark" if scheme == Qt.ColorScheme.Dark else "light"
        except AttributeError:
            return "light"

    def apply_theme(self, preference):
        theme = self.effective_theme(preference)
        qss = APP_DIR / "assets" / "themes" / f"{theme}.qss"
        try:
            QApplication.instance().setStyleSheet(qss.read_text(encoding="utf-8"))
        except OSError:
            QApplication.instance().setStyleSheet("")

    def compiler_path(self):
        return self.db.get_setting("compiler_path", r"C:\msys64\ucrt64\bin\g++.exe")

    def run_warning(self):
        if self.db.get_setting("compiler_warning_seen", "0") == "1":
            return True
        answer = QMessageBox.warning(
            self, "C++ kodini ishga tushirish",
            "Muharrirdagi C++ kod ushbu kompyuterda G++ orqali kompilyatsiya qilinadi va lokal ravishda bajariladi. "
            "Faqat tushungan va ishongan kodingizni ishga tushiring. Davom etasizmi?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.db.set_setting("compiler_warning_seen", "1")
            return True
        return False

    def apply_editor_settings(self):
        size = int(self.db.get_setting("editor_font_size", "14"))
        for editor in (self.lesson_page.editor, self.legacy_page.editor):
            font = QFont("Cascadia Code", size)
            if not font.exactMatch():
                font = QFont("Consolas", size)
            editor.setFont(font)
            editor.setTabStopDistance(editor.fontMetrics().horizontalAdvance(" ") * 4)

    def check_daily_reminder(self):
        if self.db.get_setting("notifications", "1") != "1":
            return
        now = time.localtime()
        today = time.strftime("%Y-%m-%d", now)
        if now.tm_hour < 20 or self.db.get_setting("daily_reminder_day", "") == today:
            return
        stats = self.stats.snapshot()
        if stats["today_seconds"] < stats["daily_goal_minutes"] * 60 and self.tray.isVisible():
            self.tray.showMessage("Kunlik o‘qish maqsadi",
                                  f"Bugungi maqsad: {stats['daily_goal_minutes']} daqiqa. Ilovani ochib, darsni davom ettiring.",
                                  QSystemTrayIcon.MessageIcon.Information, 8000)
        self.db.set_setting("daily_reminder_day", today)

    def map_legacy(self):
        message = (
            "Tarixiy darslar yangi roadmap bilan aynan bir xil emas. Taklif qilinayotgan eng yaqin mavzular:\n\n"
            "1 → Dars 1: C++ bilan tanishuv\n"
            "2 → Dars 6: O‘zgaruvchilar\n"
            "3 → Dars 12: Arifmetik operatorlar\n"
            "4 → Dars 15: if va else\n"
            "5 → Dars 19: while sikli\n"
            "6 → Dars 24: Funksiya asoslari\n"
            "7 → Dars 30: Massiv asoslari (jarayonda)\n\n"
            "Moslashtirish faqat tanlangan darslarning holatini yozadi. Tarixiy yozuvlar saqlanadi."
        )
        answer = QMessageBox.question(self, "Eski progressni moslashtirish", message,
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                      QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self.db.map_legacy_progress({1: 1, 2: 6, 3: 12, 4: 15, 5: 19, 6: 24, 7: 30})
            self.refresh_all()
            QMessageBox.information(self, "Moslashtirildi", "Eski darslar yaqin mavzularga bog‘landi. Tarixiy ro‘yxat saqlanib qolgan.")

    def start_fresh(self):
        answer = QMessageBox.question(
            self, "Kursni boshidan boshlash",
            "Yangi 65 darslik kursdagi progress, mashqlar, testlar va o‘qish statistikasi tozalanadi. "
            "Eski 7 dars haqidagi tarixiy yozuv saqlanadi. Davom etasizmi?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.db.restart_course()
            self.refresh_all()
            QMessageBox.information(self, "Tayyor", "65 darslik kurs 1-darsdan boshlash uchun tayyor.")

    def reset_progress(self):
        answer = QMessageBox.question(
            self, "Progressni qayta boshlash",
            "Kurs progressi, mashq urinishlari, test natijalari, qaydlar va o‘qish statistikasi o‘chiriladi. "
            "Tarixiy 7 dars haqidagi boshlang‘ich yozuv saqlanadi. Kerak bo‘lsa, avval Settings sahifasidan backup oling. O‘chirishni tasdiqlaysizmi?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.db.reset_progress()
            self.refresh_all()

    def refresh_all(self):
        self.dashboard.refresh()
        self.roadmap.refresh()
        self.all_lessons.refresh()
        self.statistics.refresh()
        self.notes.refresh()

    def flush_study_time(self):
        now = time.monotonic()
        seconds = int(now - self.session_last_flush)
        if seconds > 0:
            self.db.add_study_seconds(seconds, self.lesson_for_session)
            self.session_last_flush = now

    def closeEvent(self, event):
        self.flush_study_time()
        worker = getattr(self.lesson_page, "worker", None)
        if worker and worker.isRunning():
            worker.wait(12_000)
        event.accept()

