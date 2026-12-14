import sys
import traceback

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("C++ Learning Studio")
    app.setOrganizationName("Learning Studio")
    app.setFont(QFont("Segoe UI", 10))
    try:
        window = MainWindow()
        window.show()
    except Exception as exc:
        traceback.print_exc()
        QMessageBox.critical(None, "Ilova ishga tushmadi", f"Xato: {exc}\n\nREADME.md dagi sozlash bosqichlarini tekshiring.")
        return 1
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

