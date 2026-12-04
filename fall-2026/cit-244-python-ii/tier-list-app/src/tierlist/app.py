"""Application entry point: providers, settings, QApplication, main window."""

import sys

from PySide6.QtWidgets import QApplication

from tierlist.config import APP_NAME, CACHE_DIR
from tierlist.providers import create_providers
from tierlist.providers.cache import DiskCache
from tierlist.services.export import register_exporter
from tierlist.services.media_search import MediaSearchService
from tierlist.services.settings import load_settings
from tierlist.ui.exports import export_pdf, export_png
from tierlist.ui.main_window import MainWindow
from tierlist.ui.theme import apply_theme


def main() -> int:
    """Start the application and run the Qt event loop."""
    cache = DiskCache(CACHE_DIR)
    providers = create_providers(cache)
    service = MediaSearchService(providers)
    settings = load_settings()
    register_exporter("pdf", export_pdf)
    register_exporter("png", export_png)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    window = MainWindow(service, cache, settings)
    window.show()
    return app.exec()
