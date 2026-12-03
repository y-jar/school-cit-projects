"""Application entry point: environment, QApplication, theme, main window."""

import sys

from PySide6.QtWidgets import QApplication

from tierlist.config import APP_NAME, load_env
from tierlist.ui.main_window import MainWindow
from tierlist.ui.theme import apply_theme


def main() -> int:
    """Start the application and run the Qt event loop."""
    load_env()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    window = MainWindow()
    window.show()
    return app.exec()
