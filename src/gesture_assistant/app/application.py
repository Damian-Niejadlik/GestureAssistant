import argparse
import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from src.gesture_assistant.ui.main_window import MainWindow
from src.gesture_assistant.ui.workspace import app_icon


def main() -> int:
    parser = argparse.ArgumentParser(description="GestureAssistant")
    parser.add_argument("--config", default=None, help="Opcjonalny lokalny plik ustawień JSON")
    parser.add_argument("--demo", action="store_true", help="Podgląd bez wykonywania akcji")
    args, qt_args = parser.parse_known_args()
    application = QApplication([sys.argv[0], *qt_args])
    font = QFont()
    font.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
    font.setPointSize(10)
    application.setFont(font)
    application.setWindowIcon(app_icon())
    window = MainWindow(config_path=args.config)
    window.show()
    if args.demo:
        window._workspace.open_demo()
    return application.exec()

