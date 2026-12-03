"""Application entry point: providers, QApplication, theme, main window."""

import sys

from PySide6.QtWidgets import QApplication

from tierlist.config import APP_NAME, CACHE_DIR
from tierlist.providers import create_providers
from tierlist.providers.cache import DiskCache
from tierlist.services.media_search import MediaSearchService
from tierlist.ui.main_window import MainWindow
from tierlist.ui.theme import apply_theme


def main() -> int:
    """Start the application and run the Qt event loop."""
    cache = DiskCache(CACHE_DIR)
    providers = create_providers(cache)
    service = MediaSearchService(providers)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    window = MainWindow(service, cache)
    window.show()
    return app.exec()
