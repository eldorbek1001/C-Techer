from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QPlainTextEdit, QProgressBar, QPushButton, QRadioButton, QScrollArea, QSpinBox,
    QSplitter, QTabWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from app.components.code_editor import CodeEditor
from app.core.compiler import CompilerService
from app.ui.common import button, card, muted, progress_bar, section_header, title


def lesson_status(db, lesson_id):
    return db.lesson(lesson_id).get("status", "Not Started")


def lesson_by_id(lessons, lesson_id):
    return next(item for item in lessons if item["id"] == lesson_id)


def format_time(seconds):
    minutes = int(seconds or 0) // 60
    if minutes < 60:
        return f"{minutes} daqiqa"
    hours, left = divmod(minutes, 60)
    return f"{hours} soat {left} daqiqa"


class DashboardPage(QWidget):
    def __init__(self, db, lessons, statistics, on_continue, on_open, on_map, on_fresh):
        super().__init__()
        self.db, self.lessons, self.statistics = db, lessons, statistics
        self.on_continue, self.on_open = on_continue, on_open
        self.on_map, self.on_fresh = on_map, on_fresh
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(28, 24, 28, 24)
        self.root.setSpacing(18)
        self.refresh()

    def refresh(self):
        while self.root.count():
            item = self.root.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        stats = self.statistics.snapshot()
        self.root.addWidget(section_header("Dashboard", "O‘qish jarayoningiz va keyingi qadamingiz."))
        grid = QGridLayout()
        metrics = [
            ("Jami darslar", str(stats["total"])),
            ("Tugallangan", str(stats["completed"])),
            ("Jarayonda", str(stats["in_progress"])),
            ("Qolgan", str(stats["remaining"])),
            ("O‘qish vaqti", format_time(stats["total_seconds"])),
            ("Ketma-ket kunlar", f"{stats['current_streak']} kun"),
            ("Mashqlar yechildi", f"{stats['practice_solved']}/{stats['practice_total']}"),
            ("Test o‘rtachasi", f"{stats['quiz_average']}%" if stats["quiz_average"] is not None else "—"),
        ]
        for index, (name, value) in enumerate(metrics):
            item = card()
            layout = QVBoxLayout(item)
            layout.addWidget(muted(name))
            val = QLabel(value)
            val.setObjectName("metricValue")
            layout.addWidget(val)
            grid.addWidget(item, index // 4, index % 4)
        self.root.addLayout(grid)

        resume = card()
        resume_layout = QHBoxLayout(resume)
        info = QVBoxLayout()
        last_id = stats["last_opened"]
        if last_id:
            last = lesson_by_id(self.lessons, last_id)
            resume_title = f"Davom etish · {last['id']:02d}. {last['title']}"
            resume_desc = f"{last['module_uz']} · {lesson_status(self.db, last_id)}"
            resume_action = lambda lid=last_id: self.on_open(lid)
        else:
            resume_title = "Oldingi vazifani davom ettirish"
            resume_desc = "Lesson 7 · RPG Inventory System · 5 ta qurol va damage massivlari"
            resume_action = self.on_continue
        info.addWidget(title("Continue Learning"))
        info.addWidget(QLabel(resume_title))
        info.addWidget(muted(resume_desc))
        resume_layout.addLayout(info, 1)
        resume_layout.addWidget(button("Davom etish", resume_action, "primary"))
        self.root.addWidget(resume)

        legacy = self.db.legacy_history()
        completed_legacy = sum(item["status"] == "Completed" for item in legacy)
        history_card = card()
        history_layout = QVBoxLayout(history_card)
        history_layout.addWidget(title("Oldingi o‘quv jarayoni"))
        history_layout.addWidget(muted(f"{completed_legacy} ta eski dars tugallangan. Bu tarix yangi 65 darslik yo‘l xaritasidan alohida saqlanadi."))
        history_summary = " · ".join(
            f"{item['legacy_id']}. {item['title']} — {'Tugallangan' if item['status'] == 'Completed' else 'Jarayonda'}"
            for item in legacy
        )
        history_layout.addWidget(muted(history_summary))
        if legacy:
            history_layout.addWidget(QLabel("Davom etilayotgan vazifa: RPG Inventory System — qurollar ro‘yxati, tanlovni tekshirish va damage qiymatlari."))
        actions = QHBoxLayout()
        actions.addWidget(button("Mavzularga moslashtirish…", self.on_map))
        actions.addWidget(button("65 darsni boshidan boshlash", self.on_fresh))
        actions.addStretch()
        history_layout.addLayout(actions)
        self.root.addWidget(history_card)

        lower = QHBoxLayout()
        progress = card()
        pbox = QVBoxLayout(progress)
        pbox.addWidget(title("Learning Progress"))
        pbox.addWidget(muted(f"{stats['completed']} / 65 dars · {stats['percent']}%"))
        pbox.addWidget(progress_bar(stats["percent"]))
        for module in stats["module_progress"][:6]:
            pbox.addWidget(QLabel(f"{module['name']}  ·  {module['done']}/{module['count']}"))
        lower.addWidget(progress, 1)
        activity = card()
        abox = QVBoxLayout(activity)
        abox.addWidget(title("Weekly Activity"))
        abox.addWidget(muted(f"Bugun: {format_time(stats['today_seconds'])} · hafta: {format_time(stats['week_seconds'])}"))
        bars = QHBoxLayout()
        values = {entry["day"]: entry["seconds"] for entry in stats["calendar"][-7:]}
        from datetime import timedelta
        for offset in range(6, -1, -1):
            day = date.today() - timedelta(days=offset)
            column = QVBoxLayout()
            height = max(5, min(100, int(values.get(day.isoformat(), 0) / 60)))
            bar = QProgressBar()
            bar.setOrientation(Qt.Orientation.Vertical)
            bar.setRange(0, 100)
            bar.setValue(height)
            bar.setTextVisible(False)
            bar.setFixedHeight(90)
            column.addWidget(bar, 0, Qt.AlignmentFlag.AlignHCenter)
            column.addWidget(QLabel(day.strftime("%a")), 0, Qt.AlignmentFlag.AlignHCenter)
            bars.addLayout(column)
        abox.addLayout(bars)
        goal = max(1, stats["daily_goal_minutes"])
        daily = progress_bar(min(100, 100 * stats["today_seconds"] // (goal * 60)))
        abox.addWidget(QLabel(f"Kunlik maqsad · {goal} daqiqa"))
        abox.addWidget(daily)
        lower.addWidget(activity, 1)
        self.root.addLayout(lower)
        self.root.addStretch()


class RoadmapPage(QWidget):
    def __init__(self, db, lessons, on_open):
        super().__init__()
        self.db, self.lessons, self.on_open = db, lessons, on_open
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("Learning Roadmap", "12 modul va 65 dars · modulni ochib darslarni ko‘ring."))
        self.summary = QLabel()
        layout.addWidget(self.summary)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Darslar", "Holat", "Modul progressi"])
        self.tree.setColumnWidth(0, 490)
        self.tree.itemDoubleClicked.connect(self.open_item)
        layout.addWidget(self.tree, 1)
        self.refresh()

    def refresh(self):
        stats = __import__("app.core.statistics", fromlist=["StatisticsService"])
        self.tree.clear()
        completed = sum(lesson_status(self.db, lesson["id"]) == "Completed" for lesson in self.lessons)
        self.summary.setText(f"Kurs progressi: {completed}/65 · {round(100 * completed / 65)}%")
        module_groups = {}
        for lesson in self.lessons:
            module_groups.setdefault(lesson["module_id"], []).append(lesson)
        for group in module_groups.values():
            done = sum(lesson_status(self.db, l["id"]) == "Completed" for l in group)
            parent = QTreeWidgetItem([f"{group[0]['module_id']:02d} · {group[0]['module_uz']}",
                                      f"{done}/{len(group)} dars", f"{round(100 * done / len(group))}%"])
            parent.setData(0, Qt.ItemDataRole.UserRole, 0)
            self.tree.addTopLevelItem(parent)
            for lesson in group:
                status = lesson_status(self.db, lesson["id"])
                icon = {"Completed": "✓", "In Progress": "◌", "Not Started": "○"}.get(status, "○")
                child = QTreeWidgetItem([f"{lesson['id']:02d}. {lesson['title']}", f"{icon} {status}", f"{lesson['minutes']} daqiqa"])
                child.setData(0, Qt.ItemDataRole.UserRole, lesson["id"])
                parent.addChild(child)
            parent.setExpanded(group[0]["module_id"] <= 2)
        self.tree.expandToDepth(0)

    def open_item(self, item, _column=0):
        lesson_id = item.data(0, Qt.ItemDataRole.UserRole)
        if lesson_id:
            self.on_open(int(lesson_id))


class LessonsPage(QWidget):
    def __init__(self, db, lessons, on_open):
        super().__init__()
        self.db, self.lessons, self.on_open = db, lessons, on_open
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("All Lessons", "Barcha darslarni modul, daraja yoki nom bo‘yicha qidiring."))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Dars yoki modul nomi…")
        self.search.textChanged.connect(self.refresh)
        layout.addWidget(self.search)
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(self.open_selected)
        layout.addWidget(self.list, 1)
        self.refresh()

    def refresh(self, _text=""):
        query = self.search.text().casefold()
        self.list.clear()
        for lesson in self.lessons:
            label = f"{lesson['id']:02d}  ·  {lesson['title']}  —  {lesson['module_uz']}  ·  {lesson_status(self.db, lesson['id'])}"
            if query in label.casefold():
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, lesson["id"])
                self.list.addItem(item)

    def open_selected(self, item=None):
        item = item or self.list.currentItem()
        if item:
            self.on_open(item.data(Qt.ItemDataRole.UserRole))


class CompileWorker(QThread):
    finished_result = Signal(object)

    def __init__(self, compiler, source, compiler_path, should_run, stdin):
        super().__init__()
        self.compiler, self.source = compiler, source
        self.compiler_path, self.should_run, self.stdin = compiler_path, should_run, stdin

    def run(self):
        result = self.compiler.compile(self.source, self.compiler_path, run=self.should_run, stdin=self.stdin)
        self.finished_result.emit(result)


class LessonPage(QWidget):
    def __init__(self, db, lessons, compiler_path, run_warning, on_status):
        super().__init__()
        self.db, self.lessons = db, lessons
        self.compiler_path, self.run_warning, self.on_status = compiler_path, run_warning, on_status
        self.current = None
        self.compiler = CompilerService()
        self.worker = None
        outer = QVBoxLayout(self)
        outer.setContentsMargins(28, 20, 28, 24)
        head = QHBoxLayout()
        self.heading = QLabel("Darsni tanlang")
        self.heading.setObjectName("pageTitle")
        self.meta = muted("65 darslik kurs")
        hinfo = QVBoxLayout()
        hinfo.addWidget(self.heading)
        hinfo.addWidget(self.meta)
        head.addLayout(hinfo, 1)
        self.bookmark = button("☆ Saqlash", self.toggle_bookmark)
        head.addWidget(self.bookmark)
        outer.addLayout(head)
        self.tabs = QTabWidget()
        outer.addWidget(self.tabs, 1)
        self.theory_tab = QWidget()
        self.examples_tab = QWidget()
        self.practice_tab = QWidget()
        self.editor_tab = QWidget()
        self.quiz_tab = QWidget()
        self.summary_tab = QWidget()
        self.tabs.addTab(self.theory_tab, "Nazariya")
        self.tabs.addTab(self.examples_tab, "Misollar")
        self.tabs.addTab(self.practice_tab, "Mashqlar")
        self.tabs.addTab(self.editor_tab, "Kod muharriri")
        self.tabs.addTab(self.quiz_tab, "Mini test")
        self.tabs.addTab(self.summary_tab, "Yakun")
        self.tabs.currentChanged.connect(self.section_changed)
        self.build_editor()

    def set_lesson(self, lesson_id):
        self.current = lesson_by_id(self.lessons, int(lesson_id))
        self.db.touch_lesson(self.current["id"], "Theory")
        lesson = self.current
        self.heading.setText(f"{lesson['id']:02d}. {lesson['title']}")
        self.meta.setText(f"{lesson['module_uz']} · {lesson['difficulty']} · taxminan {lesson['minutes']} daqiqa · {lesson_status(self.db, lesson['id'])}")
        self.bookmark.setText("★ Saqlangan" if lesson["id"] in self.db.bookmarked_lessons() else "☆ Saqlash")
        self.render_theory()
        self.render_examples()
        self.render_practice()
        self.render_quiz()
        self.render_summary()
        self.load_file()
        self.on_status()

    def clear_layout(self, widget):
        layout = widget.layout()
        if layout:
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
        else:
            layout = QVBoxLayout(widget)
        return layout

    def render_theory(self):
        lesson = self.current
        layout = self.clear_layout(self.theory_tab)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(title(lesson["goal"]))
        layout.addWidget(section_header("O‘quv maqsadlari"))
        for objective in lesson["objectives"]:
            layout.addWidget(QLabel("•  " + objective))
        layout.addWidget(section_header("Nazariya"))
        intro = QLabel(lesson["theory"]["intro"])
        intro.setWordWrap(True)
        layout.addWidget(intro)
        for concept in lesson["theory"]["concepts"]:
            label = QLabel("•  " + concept)
            label.setWordWrap(True)
            layout.addWidget(label)
        syntax_label = QLabel("Sintaksis namunasi")
        syntax_label.setObjectName("subheading")
        layout.addWidget(syntax_label)
        syntax = QPlainTextEdit(lesson["theory"]["syntax"])
        syntax.setReadOnly(True)
        syntax.setMaximumHeight(210)
        syntax.setObjectName("codeBlock")
        layout.addWidget(syntax)
        layout.addWidget(muted(lesson["theory"]["note"]))
        worked = QCheckBox("Nazariyani o‘qidim va asosiy tushunchalarni ko‘rib chiqdim")
        worked.setChecked(bool(self.db.lesson(lesson["id"])["theory_done"]))
        worked.toggled.connect(lambda value: self.save_flag("theory", value))
        layout.addWidget(worked)
        layout.addStretch()

    def render_examples(self):
        layout = self.clear_layout(self.examples_tab)
        layout.setContentsMargins(18, 18, 18, 18)
        for index, example in enumerate(self.current["examples"], start=1):
            block = card()
            vbox = QVBoxLayout(block)
            vbox.addWidget(title(f"Misol {index} · {example['title']}", 17))
            vbox.addWidget(muted(example["explanation"]))
            code = QPlainTextEdit(example["code"])
            code.setReadOnly(True)
            code.setObjectName("codeBlock")
            code.setMaximumHeight(250)
            vbox.addWidget(code)
            vbox.addWidget(QLabel("Terminal natijasi"))
            out = QPlainTextEdit(example["output"])
            out.setReadOnly(True)
            out.setMaximumHeight(90)
            out.setObjectName("terminal")
            vbox.addWidget(out)
            vbox.addWidget(muted("Qatorlar bo‘yicha izohlar:\n" + "\n".join(example["line_notes"])))
            layout.addWidget(block)
        layout.addStretch()

    def render_practice(self):
        layout = self.clear_layout(self.practice_tab)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(muted("Avval o‘zingiz urinib ko‘ring. Hint tugmasini kerak bo‘lsa oching; bajarganingizni belgilash natijalarni saqlaydi."))
        self.practice_checks = []
        for practice in self.current["practice"]:
            block = card()
            box = QVBoxLayout(block)
            box.addWidget(title(f"{practice['title']} · {practice['difficulty']}", 16))
            prompt = QLabel(practice["statement"])
            prompt.setWordWrap(True)
            box.addWidget(prompt)
            box.addWidget(muted(f"Kirish namunasi: {practice['input']}\nKutilgan natija: {practice['output']}"))
            row = QHBoxLayout()
            hint = button("Hintni ko‘rsatish")
            hint_text = muted(practice["hint"])
            hint_text.hide()
            hint.clicked.connect(lambda _=False, w=hint_text, b=hint: (w.setVisible(not w.isVisible()), b.setText("Hintni yashirish" if w.isVisible() else "Hintni ko‘rsatish")))
            row.addWidget(hint)
            attempted = QCheckBox("Bajardim / tekshirdim")
            state = self.db.practice_state(self.current["id"], practice["id"])
            attempted.setChecked(bool(state["solved"]))
            attempted.toggled.connect(lambda checked, pid=practice["id"], box=attempted: self.record_practice(pid, checked, box))
            row.addWidget(attempted)
            row.addWidget(button("Xato urinishni qayd etish", lambda pid=practice["id"]: self.record_wrong(pid)))
            row.addStretch()
            box.addLayout(row)
            box.addWidget(hint_text)
            self.practice_checks.append(attempted)
            layout.addWidget(block)
        layout.addStretch()

    def render_quiz(self):
        layout = self.clear_layout(self.quiz_tab)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(muted("Har savolga bitta javob tanlang, keyin natijani yuboring. Izohlar javobdan keyin ochiladi."))
        self.quiz_groups = []
        for number, question in enumerate(self.current["quiz"], start=1):
            block = card()
            box = QVBoxLayout(block)
            box.addWidget(title(f"{number}. {question['type']}", 16))
            prompt = QLabel(question["question"])
            prompt.setWordWrap(True)
            box.addWidget(prompt)
            group = QButtonGroup(self)
            group.setExclusive(True)
            for index, choice in enumerate(question["choices"]):
                radio = QRadioButton(choice)
                group.addButton(radio, index)
                box.addWidget(radio)
            explanation = muted(question["explanation"])
            explanation.hide()
            box.addWidget(explanation)
            self.quiz_groups.append((group, question, explanation))
            layout.addWidget(block)
        submit = button("Testni tekshirish", self.submit_quiz, "primary")
        layout.addWidget(submit)
        self.quiz_result = QLabel()
        layout.addWidget(self.quiz_result)
        layout.addStretch()

    def render_summary(self):
        layout = self.clear_layout(self.summary_tab)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addWidget(section_header("Dars yakuni"))
        for item in self.current["summary"]:
            layout.addWidget(QLabel("•  " + item))
        layout.addWidget(QLabel("Keyingi darsga tayyorgarlik"))
        layout.addWidget(muted(self.current["next_prep"]))
        flags = self.db.lesson(self.current["id"])
        self.practice_confirm = QCheckBox("Kamida bitta mashqni muharrirda bajarib, natijani tekshirdim")
        self.practice_confirm.setText("Kamida bitta mashqni muharrirda bajarib, natijani tekshirdim")
        self.practice_confirm.setChecked(bool(flags["practice_done"]))
        self.practice_confirm.toggled.connect(lambda value: self.save_flag("practice", value))
        self.quiz_confirm = QCheckBox("Mini testni ishlab chiqdim")
        self.quiz_confirm.setChecked(bool(flags["quiz_done"]))
        self.quiz_confirm.toggled.connect(lambda value: self.save_flag("quiz", value))
        layout.addWidget(self.practice_confirm)
        layout.addWidget(self.quiz_confirm)
        status = QLabel("")
        status.setObjectName("statusLabel")
        layout.addWidget(status)
        current = self.db.lesson(self.current["id"])
        status.setText(f"Holat: {current['status']} · nazariya {('✓' if current['theory_done'] else '○')} · mashq {('✓' if current['practice_done'] else '○')} · test {('✓' if current['quiz_done'] else '○')}")
        actions = QHBoxLayout()
        actions.addWidget(button("Darsni tugallangan deb belgilash", self.complete_lesson, "primary"))
        if self.current["id"] < 65:
            actions.addWidget(button("Keyingi dars →", lambda: self.set_lesson(self.current["id"] + 1)))
        layout.addLayout(actions)
        layout.addStretch()

    def build_editor(self):
        layout = QVBoxLayout(self.editor_tab)
        layout.setContentsMargins(10, 10, 10, 10)
        toolbar = QHBoxLayout()
        self.file_picker = QComboBox()
        self.file_picker.addItems(["main.cpp", "practice.cpp"])
        self.file_picker.currentTextChanged.connect(self.load_file)
        toolbar.addWidget(QLabel("Fayl"))
        toolbar.addWidget(self.file_picker)
        toolbar.addStretch()
        toolbar.addWidget(button("Nusxa olish", self.copy_code))
        toolbar.addWidget(button("Joylash", self.paste_code))
        toolbar.addWidget(button("Saqlash", self.save_code))
        self.compile_button = button("Compile", lambda: self.compile_code(False), "secondary")
        self.run_button = button("Run Code", lambda: self.compile_code(True), "primary")
        toolbar.addWidget(self.compile_button)
        toolbar.addWidget(self.run_button)
        layout.addLayout(toolbar)
        splitter = QSplitter(Qt.Orientation.Vertical)
        self.editor = CodeEditor()
        splitter.addWidget(self.editor)
        panel = QWidget()
        pbox = QVBoxLayout(panel)
        pbox.setContentsMargins(0, 0, 0, 0)
        input_row = QHBoxLayout()
        input_row.addWidget(QLabel("Dastur inputi (cin uchun, ixtiyoriy)"))
        input_row.addStretch()
        pbox.addLayout(input_row)
        self.stdin = QPlainTextEdit()
        self.stdin.setPlaceholderText("Masalan: 4\\nAli")
        self.stdin.setMaximumHeight(70)
        pbox.addWidget(self.stdin)
        pbox.addWidget(QLabel("Terminal output / compiler xabarlari"))
        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setObjectName("terminal")
        self.terminal.setMaximumHeight(170)
        pbox.addWidget(self.terminal)
        self.compile_status = QLabel("G++ C++17 · bajarish limiti 10 soniya")
        pbox.addWidget(self.compile_status)
        splitter.addWidget(panel)
        splitter.setSizes([480, 220])
        layout.addWidget(splitter, 1)

    def current_filename(self):
        return self.file_picker.currentText()

    def load_file(self, *_):
        if not self.current:
            return
        name = self.current_filename()
        with self.db.connect() as conn:
            row = conn.execute("SELECT source FROM lesson_files WHERE lesson_id=? AND file_name=?",
                               (self.current["id"], name)).fetchone()
        if row:
            code = row[0]
        elif name == "main.cpp":
            code = self.current["examples"][0]["code"]
        else:
            code = "#include <iostream>\n\nint main() {\n    // Mashq yechimingizni shu yerda yozing.\n    return 0;\n}\n"
        self.editor.blockSignals(True)
        self.editor.setPlainText(code)
        self.editor.blockSignals(False)

    def save_code(self):
        if not self.current:
            return
        self.db.save_file(self.current["id"], self.current_filename(), self.editor.toPlainText())
        self.compile_status.setText(f"{self.current_filename()} lokal bazaga saqlandi.")

    def copy_code(self):
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.editor.toPlainText())

    def paste_code(self):
        from PySide6.QtWidgets import QApplication
        self.editor.insertPlainText(QApplication.clipboard().text())

    def compile_code(self, should_run):
        if not self.current or (self.worker and self.worker.isRunning()):
            return
        if should_run and not self.run_warning():
            return
        self.save_code()
        self.compile_button.setEnabled(False)
        self.run_button.setEnabled(False)
        self.compile_status.setText("Kompilyatsiya davom etmoqda…")
        self.worker = CompileWorker(CompilerService(), self.editor.toPlainText(), self.compiler_path(),
                                   should_run, self.stdin.toPlainText())
        self.worker.finished_result.connect(self.compile_finished)
        self.worker.start()

    def compile_finished(self, result):
        self.compile_button.setEnabled(True)
        self.run_button.setEnabled(True)
        self.terminal.setPlainText(result.error if result.error else result.output)
        state = "Muvaffaqiyatli" if result.ok else ("Vaqt chegarasi" if result.timed_out else "Xatolik")
        self.compile_status.setText(f"{state} · {result.elapsed_ms} ms")

    def compiler_path(self):
        return self.db.get_setting("compiler_path", "")

    def toggle_bookmark(self):
        if self.current:
            saved = self.db.toggle_bookmark(self.current["id"])
            self.bookmark.setText("★ Saqlangan" if saved else "☆ Saqlash")
            self.on_status()

    def save_flag(self, flag, value):
        if not self.current:
            return
        kwargs = {flag: value}
        self.db.update_lesson_flags(self.current["id"], **kwargs)
        self.meta.setText(f"{self.current['module_uz']} · {self.current['difficulty']} · {lesson_status(self.db, self.current['id'])}")
        self.on_status()

    def record_practice(self, practice_id, checked, checkbox):
        if not self.current:
            return
        if not checked:
            checkbox.blockSignals(True)
            checkbox.setChecked(True)
            checkbox.blockSignals(False)
            return
        self.db.record_practice(self.current["id"], practice_id, True)
        self.db.update_lesson_flags(self.current["id"], practice=True)
        self.on_status()

    def record_wrong(self, practice_id):
        if self.current:
            self.db.record_practice(self.current["id"], practice_id, False)
            self.on_status()

    def submit_quiz(self):
        if not self.current:
            return
        answers = [group.checkedId() for group, _, _ in self.quiz_groups]
        if any(answer < 0 for answer in answers):
            QMessageBox.information(self, "Javoblar yetarli emas", "Tekshirishdan oldin barcha savollarga javob tanlang.")
            return
        score = 0
        for answer, (group, question, explanation) in zip(answers, self.quiz_groups):
            correct = answer == question["answer"]
            score += int(correct)
            explanation.setText(("✓ To‘g‘ri. " if correct else "✗ Noto‘g‘ri. ") + question["explanation"])
            explanation.show()
        total = len(answers)
        self.db.record_quiz(self.current["id"], score, total)
        self.db.update_lesson_flags(self.current["id"], quiz=True)
        self.quiz_result.setText(f"Natija: {score}/{total} · {round(100 * score / total)}%")
        self.on_status()

    def complete_lesson(self):
        flags = self.db.lesson(self.current["id"])
        if not all(flags[key] for key in ("theory_done", "practice_done", "quiz_done")):
            choice = QMessageBox.question(self, "Darsni tasdiqlash",
                "Nazariya, mashq va mini test bilan ishlaganingizni o‘zingiz tasdiqlaysizmi?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if choice != QMessageBox.StandardButton.Yes:
                return
        self.db.update_lesson_flags(self.current["id"], completed=True)
        self.on_status()
        self.render_summary()

    def section_changed(self, index):
        if self.current:
            names = ["Theory", "Examples", "Practice", "Editor", "Quiz", "Summary"]
            self.db.touch_lesson(self.current["id"], names[index])


class PracticePage(QWidget):
    def __init__(self, db, lessons, on_open_lesson):
        super().__init__()
        self.db, self.lessons, self.on_open_lesson = db, lessons, on_open_lesson
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("Practice Zone", "Mashqni tanlang, shartni ko‘rib, yechimingizni muharrirda yozing."))
        self.lesson_select = QComboBox()
        for lesson in lessons:
            self.lesson_select.addItem(f"{lesson['id']:02d}. {lesson['title']}", lesson["id"])
        self.lesson_select.currentIndexChanged.connect(self.refresh)
        layout.addWidget(self.lesson_select)
        self.content = QVBoxLayout()
        self.content.setSpacing(12)
        layout.addLayout(self.content)
        self.content.addStretch()
        self.refresh()

    def refresh(self, *_):
        while self.content.count():
            item = self.content.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        lesson_id = self.lesson_select.currentData()
        if not lesson_id: return
        lesson = lesson_by_id(self.lessons, lesson_id)
        for practice in lesson["practice"]:
            item = card()
            box = QVBoxLayout(item)
            box.addWidget(title(f"{practice['title']} · {practice['difficulty']}", 16))
            statement = QLabel(practice["statement"])
            statement.setWordWrap(True)
            box.addWidget(statement)
            box.addWidget(muted(f"Kirish: {practice['input']} · Natija: {practice['output']}"))
            hint = button("Hintni ochish")
            hint_label = muted(practice["hint"])
            hint_label.hide()
            hint.clicked.connect(lambda _=False, w=hint_label, b=hint: (w.setVisible(not w.isVisible()), b.setText("Hintni yashirish" if w.isVisible() else "Hintni ochish")))
            box.addWidget(hint)
            box.addWidget(hint_label)
            row = QHBoxLayout()
            row.addWidget(button("Muharrirni ochish", lambda lid=lesson_id: self.on_open_lesson(lid)))
            solved = QCheckBox("Yechdim")
            state = self.db.practice_state(lesson_id, practice["id"])
            solved.setChecked(bool(state["solved"]))
            solved.toggled.connect(lambda value, lid=lesson_id, pid=practice["id"]: self.record(lid, pid, True) if value else None)
            row.addWidget(button("Xato urinishni qayd etish", lambda lid=lesson_id, pid=practice["id"]: self.record(lid, pid, False)))
            row.addWidget(solved)
            row.addStretch()
            box.addLayout(row)
            self.content.addWidget(item)
        self.content.addStretch()

    def record(self, lesson_id, practice_id, value):
        self.db.record_practice(lesson_id, practice_id, value)
        if value:
            self.db.update_lesson_flags(lesson_id, practice=True)


class QuizPage(QWidget):
    def __init__(self, db, lessons):
        super().__init__()
        self.db, self.lessons = db, lessons
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("Quizzes", "Har dars mini testidagi besh savolni ishlang."))
        self.select = QComboBox()
        for lesson in lessons:
            self.select.addItem(f"{lesson['id']:02d}. {lesson['title']}", lesson["id"])
        self.select.currentIndexChanged.connect(self.render)
        layout.addWidget(self.select)
        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.body = QWidget()
        self.form = QVBoxLayout(self.body)
        self.area.setWidget(self.body)
        layout.addWidget(self.area, 1)
        self.render()

    def render(self, *_):
        while self.form.count():
            item = self.form.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        lesson = lesson_by_id(self.lessons, self.select.currentData())
        self.groups = []
        for num, q in enumerate(lesson["quiz"], 1):
            block = card()
            box = QVBoxLayout(block)
            box.addWidget(title(f"{num}. {q['type']}", 16))
            prompt = QLabel(q["question"])
            prompt.setWordWrap(True)
            box.addWidget(prompt)
            group = QButtonGroup(self)
            for index, choice in enumerate(q["choices"]):
                option = QRadioButton(choice)
                group.addButton(option, index)
                box.addWidget(option)
            result = muted(q["explanation"])
            result.hide()
            box.addWidget(result)
            self.groups.append((group, q, result))
            self.form.addWidget(block)
        self.result_label = QLabel()
        self.form.addWidget(button("Javoblarni yuborish", self.submit, "primary"))
        self.form.addWidget(self.result_label)
        self.form.addStretch()

    def submit(self):
        answers = [group.checkedId() for group, _, _ in self.groups]
        if any(answer == -1 for answer in answers):
            QMessageBox.information(self, "Javoblar yetarli emas", "Testni topshirishdan oldin barcha savollarga javob belgilang.")
            return
        score = 0
        for answer, (group, q, explain) in zip(answers, self.groups):
            ok = answer == q["answer"]
            score += int(ok)
            explain.setText(("✓ To‘g‘ri. " if ok else "✗ Noto‘g‘ri. ") + q["explanation"])
            explain.show()
        lesson_id = self.select.currentData()
        self.db.record_quiz(lesson_id, score, len(answers))
        self.db.update_lesson_flags(lesson_id, quiz=True)
        self.result_label.setText(f"Natija: {score}/{len(answers)} · {round(100 * score / len(answers))}%")


class StatisticsPage(QWidget):
    def __init__(self, db, statistics):
        super().__init__()
        self.db, self.statistics = db, statistics
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(28, 24, 28, 24)
        self.refresh()

    def refresh(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        s = self.statistics.snapshot()
        self.layout.addWidget(section_header("Statistics", "Barcha ko‘rsatkichlar lokal SQLite ma’lumotidan hisoblanadi."))
        grid = QGridLayout()
        items = [
            ("Darslar", f"{s['completed']} tugallangan · {s['in_progress']} boshlangan · {s['remaining']} qolgan"),
            ("Progress", f"{s['percent']}% · {s['completed']}/{s['total']}"),
            ("O‘qish vaqti", f"Bugun {format_time(s['today_seconds'])} · hafta {format_time(s['week_seconds'])} · oy {format_time(s['month_seconds'])} · jami {format_time(s['total_seconds'])}"),
            ("Streak", f"Hozir {s['current_streak']} kun · rekord {s['longest_streak']} kun · faol kunlar {s['active_days']}"),
            ("Mashqlar", f"{s['practice_solved']}/{s['practice_total']} bajarilgan · {s['practice_wrong']} xato · {s['practice_reattempts']} qayta urinish"),
            ("Testlar", f"{s['quiz_count']} ta · o‘rtacha {s['quiz_average'] if s['quiz_average'] is not None else '—'}% · yuqori {s['quiz_high'] if s['quiz_high'] is not None else '—'}% · past {s['quiz_low'] if s['quiz_low'] is not None else '—'}%"),
        ]
        for i, (label, value) in enumerate(items):
            c = card()
            box = QVBoxLayout(c)
            box.addWidget(muted(label))
            value_label = QLabel(value)
            value_label.setWordWrap(True)
            box.addWidget(value_label)
            grid.addWidget(c, i // 3, i % 3)
        self.layout.addLayout(grid)
        self.layout.addWidget(section_header("Modul progressi"))
        for module in s["module_progress"]:
            row = QHBoxLayout()
            row.addWidget(QLabel(module["name"]), 2)
            row.addWidget(progress_bar(module["percent"]), 3)
            row.addWidget(QLabel(f"{module['done']}/{module['count']}"))
            self.layout.addLayout(row)
        self.layout.addWidget(section_header("Learning Calendar", "So‘nggi 52 haftadagi o‘qish vaqti · rang qanchalik to‘q bo‘lsa, vaqt shunchalik ko‘p."))
        activity = {item["day"]: item["seconds"] for item in s["calendar"]}
        grid_widget = QWidget()
        heat = QGridLayout(grid_widget)
        heat.setSpacing(3)
        for index, item in enumerate(s["calendar"]):
            week, weekday = divmod(index, 7)
            seconds = item["seconds"]
            level = 0 if seconds <= 0 else (1 if seconds < 900 else (2 if seconds < 1800 else (3 if seconds < 3600 else 4)))
            square = QFrame()
            square.setFixedSize(12, 12)
            square.setToolTip(f"{item['day']}: {format_time(seconds)}")
            square.setProperty("heat", level)
            heat.addWidget(square, weekday, week)
        self.layout.addWidget(grid_widget)
        self.layout.addStretch()


class NotesPage(QWidget):
    def __init__(self, db, lessons, on_open):
        super().__init__()
        self.db, self.lessons, self.on_open = db, lessons, on_open
        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.select_item)
        layout.addWidget(self.list, 1)
        right = QVBoxLayout()
        self.current_label = QLabel("Dars tanlang")
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Shaxsiy qaydlaringiz shu qurilmada saqlanadi…")
        right.addWidget(self.current_label)
        right.addWidget(self.editor, 1)
        right.addWidget(button("Qaydni saqlash", self.save, "primary"))
        layout.addLayout(right, 3)
        self.refresh()

    def refresh(self):
        self.list.clear()
        bookmarked = set(self.db.bookmarked_lessons())
        with self.db.connect() as conn:
            noted = {r[0] for r in conn.execute("SELECT lesson_id FROM lesson_notes WHERE note!=''")}
        ids = sorted(bookmarked | noted)
        for lesson_id in ids:
            lesson = lesson_by_id(self.lessons, lesson_id)
            item = QListWidgetItem(f"{'★ ' if lesson_id in bookmarked else ''}{lesson_id:02d}. {lesson['title']}")
            item.setData(Qt.ItemDataRole.UserRole, lesson_id)
            self.list.addItem(item)
        if not ids:
            self.list.addItem("Hali qayd yoki saqlangan dars yo‘q")

    def select_item(self, current, _previous=None):
        if not current or current.data(Qt.ItemDataRole.UserRole) is None:
            return
        lesson_id = current.data(Qt.ItemDataRole.UserRole)
        self.current_id = lesson_id
        lesson = lesson_by_id(self.lessons, lesson_id)
        self.current_label.setText(f"{lesson['id']:02d}. {lesson['title']}")
        self.editor.setPlainText(self.db.note(lesson_id))

    def save(self):
        if getattr(self, "current_id", None):
            self.db.save_note(self.current_id, self.editor.toPlainText())
            self.refresh()


class ProjectsPage(QWidget):
    def __init__(self, lessons, on_open):
        super().__init__()
        self.lessons, self.on_open = lessons, on_open
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("My Projects", "Kursning so‘nggi 8 darsi amaliy loyiha sifatida tashkil qilingan."))
        for lesson in [item for item in lessons if item["module_id"] == 12]:
            block = card()
            row = QHBoxLayout(block)
            info = QVBoxLayout()
            info.addWidget(title(f"{lesson['id']:02d}. {lesson['title']}", 16))
            info.addWidget(muted(lesson["goal"]))
            row.addLayout(info, 1)
            row.addWidget(button("Dars va muharrir", lambda lid=lesson["id"]: on_open(lid), "primary"))
            layout.addWidget(block)
        layout.addStretch()


class SettingsPage(QWidget):
    def __init__(self, db, apply_theme, on_reset, on_save=None):
        super().__init__()
        self.db, self.apply_theme, self.on_reset, self.on_save = db, apply_theme, on_reset, on_save
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("Settings", "Mahalliy ilova sozlamalari."))
        form = QFormLayout()
        self.profile_name = QLineEdit(db.get_setting("profile_name", "Learner"))
        form.addRow("O‘quvchi profili", self.profile_name)
        self.theme = QComboBox()
        self.theme.addItem("Tizim sozlamasi", "system")
        self.theme.addItem("Dark mode", "dark")
        self.theme.addItem("Light mode", "light")
        self.theme.setCurrentIndex(max(0, self.theme.findData(db.get_setting("theme", "system"))))
        self.theme.currentIndexChanged.connect(self.change_theme)
        form.addRow("Rang mavzusi", self.theme)
        compiler_row = QHBoxLayout()
        self.compiler = QLineEdit(db.get_setting("compiler_path", r"C:\msys64\ucrt64\bin\g++.exe"))
        compiler_row.addWidget(self.compiler, 1)
        compiler_row.addWidget(button("Tanlash…", self.pick_compiler))
        form.addRow("G++ manzili", compiler_row)
        self.font_size = QSpinBox()
        self.font_size.setRange(10, 24)
        self.font_size.setValue(int(db.get_setting("editor_font_size", "14")))
        form.addRow("Muharrir shrift o‘lchami", self.font_size)
        self.daily_goal = QSpinBox()
        self.daily_goal.setRange(5, 600)
        self.daily_goal.setSuffix(" daqiqa")
        self.daily_goal.setValue(int(db.get_setting("daily_goal_minutes", "30")))
        form.addRow("Kunlik o‘qish maqsadi", self.daily_goal)
        self.notifications = QCheckBox("Kunlik o‘qish eslatmasi")
        self.notifications.setChecked(db.get_setting("notifications", "1") == "1")
        form.addRow("Bildirishnomalar", self.notifications)
        language = QLabel("O‘zbek tili")
        form.addRow("Ilova tili", language)
        layout.addLayout(form)
        layout.addWidget(button("Sozlamalarni saqlash", self.save, "primary"))
        layout.addWidget(section_header("Ma’lumotlar va zaxira nusxa"))
        actions = QHBoxLayout()
        actions.addWidget(button("SQLite backup…", self.backup))
        actions.addWidget(button("JSON eksport…", self.export))
        actions.addWidget(button("Progressni qayta boshlash…", self.on_reset))
        layout.addLayout(actions)
        layout.addWidget(muted(f"Mahalliy baza: {db.path}"))
        layout.addStretch()

    def change_theme(self):
        value = self.theme.currentData()
        self.db.set_setting("theme", value)
        self.apply_theme(value)

    def pick_compiler(self):
        path, _ = QFileDialog.getOpenFileName(self, "G++ kompilyatorini tanlang", self.compiler.text(), "Executable (*.exe);;All files (*)")
        if path:
            self.compiler.setText(path)

    def save(self):
        self.db.set_setting("compiler_path", self.compiler.text().strip())
        self.db.set_setting("editor_font_size", self.font_size.value())
        self.db.set_setting("daily_goal_minutes", self.daily_goal.value())
        self.db.set_setting("profile_name", self.profile_name.text().strip() or "Learner")
        self.db.set_setting("notifications", int(self.notifications.isChecked()))
        if self.on_save:
            self.on_save()
        QMessageBox.information(self, "Saqlandi", "Sozlamalar lokal bazaga saqlandi.")

    def backup(self):
        path, _ = QFileDialog.getSaveFileName(self, "SQLite zaxira nusxasi", "C++ Learning Studio backup.sqlite3", "SQLite (*.sqlite3 *.db)")
        if path:
            self.db.export_backup(path)
            QMessageBox.information(self, "Backup tayyor", f"Fayl saqlandi:\n{path}")

    def export(self):
        path, _ = QFileDialog.getSaveFileName(self, "Ma’lumotlarni JSON eksport qilish", "cpp-learning-studio-export.json", "JSON (*.json)")
        if path:
            self.db.export_json(path)
            QMessageBox.information(self, "Eksport tayyor", f"Fayl saqlandi:\n{path}")


class LegacyPracticePage(QWidget):
    def __init__(self, db, run_warning, compiler_path):
        super().__init__()
        self.db, self.run_warning, self.compiler_path = db, run_warning, compiler_path
        self.worker = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.addWidget(section_header("Oldingi Lesson 7 · RPG Inventory System", "Tarixiy vazifa. Yangi 65 darslik roadmap bilan alohida saqlanadi."))
        tasks = QLabel("• 5 ta qurolni string array ichida saqlash\n• for orqali ro‘yxatni chiqarish\n• Tanlovni olib, if bilan tekshirish\n• Tanlangan qurolni ko‘rsatish\n• Bonus: damage array qo‘shish")
        layout.addWidget(tasks)
        self.editor = CodeEditor()
        self.editor.setPlainText(self.db.get_setting("legacy_editor", "#include <iostream>\n#include <string>\n\nint main() {\n    std::string qurollar[] = {\"Qilich\", \"Kamon\", \"Bolta\", \"Nayza\", \"Xanjar\"};\n    int damage[] = {25, 18, 32, 21, 14};\n\n    // Vazifani shu yerda davom ettiring.\n    for (int i = 0; i < 5; ++i) {\n        std::cout << i + 1 << \". \" << qurollar[i] << \"\\n\";\n    }\n}\n"))
        layout.addWidget(self.editor, 1)
        actions = QHBoxLayout()
        actions.addWidget(button("Saqlash", self.save))
        self.run_button = button("Run", self.run, "primary")
        actions.addWidget(self.run_button)
        layout.addLayout(actions)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumHeight(130)
        self.output.setObjectName("terminal")
        layout.addWidget(self.output)

    def save(self):
        self.db.set_setting("legacy_editor", self.editor.toPlainText())
        QMessageBox.information(self, "Saqlandi", "RPG mashqingiz lokal bazaga saqlandi.")

    def run(self):
        if (self.worker and self.worker.isRunning()) or not self.run_warning():
            return
        self.db.set_setting("legacy_editor", self.editor.toPlainText())
        self.run_button.setEnabled(False)
        self.output.setPlainText("Dastur kompilyatsiya qilinib ishga tushmoqda…")
        self.worker = CompileWorker(CompilerService(), self.editor.toPlainText(), self.compiler_path(), True, "")
        self.worker.finished_result.connect(self.run_finished)
        self.worker.start()

    def run_finished(self, result):
        self.run_button.setEnabled(True)
        self.output.setPlainText(result.error or result.output)

