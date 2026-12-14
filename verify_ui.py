"""Offscreen UI construction and navigation smoke check."""

import os
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.core.database import Database
from app.ui.main_window import MainWindow


app = QApplication([])
with tempfile.TemporaryDirectory(dir="database") as temporary:
    window = MainWindow(Database(Path(temporary) / "ui.sqlite3"))
    window.show()
    app.processEvents()
    assert window.stack.currentWidget() is window.dashboard
    assert len(window.dashboard.db.legacy_history()) == 7
    window.navigate("roadmap")
    app.processEvents()
    assert window.stack.currentWidget() is window.roadmap
    window.open_lesson(1)
    app.processEvents()
    assert window.lesson_page.current["id"] == 1
    assert window.lesson_page.file_picker.currentText() == "main.cpp"
    window.lesson_page.tabs.setCurrentIndex(3)
    app.processEvents()
    assert "int main" in window.lesson_page.editor.toPlainText()
    window.navigate("statistics")
    app.processEvents()
    window.close()
    app.processEvents()
    del window

app.quit()
print("Qt UI construction, roadmap navigation and lesson editor: OK")
