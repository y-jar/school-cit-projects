"""Sidebar: ribbon plus the swapped Add items and Options panels."""

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QStackedWidget, QVBoxLayout, QWidget

from tierlist.models import MediaItem, TierList
from tierlist.providers.cache import DiskCache
from tierlist.services.media_search import MediaSearchService
from tierlist.ui.panels.add_items import AddItemsPanel
from tierlist.ui.panels.options import OptionsPanel
from tierlist.ui.ribbon import RibbonBar

PANEL_INDEX_ADD_ITEMS = 0
PANEL_INDEX_OPTIONS = 1


class Sidebar(QWidget):
    """The left sidebar hosting the ribbon and the swapped panels."""

    place_requested = Signal(object)
    imported = Signal(object)
    options_changed = Signal()
    size_changed = Signal(int, int)

    def __init__(
        self,
        service: MediaSearchService,
        cache: DiskCache,
        tier_list: TierList,
        assets_dir: Path | None = None,
        parent: QWidget | None = None,
    ) -> None:
        """Create the ribbon, the panels, and the swapping stack."""
        super().__init__(parent)
        self._ribbon = RibbonBar()
        self._stack = QStackedWidget()
        self.add_panel = AddItemsPanel(service, cache, assets_dir)
        self.options_panel = OptionsPanel(tier_list)
        self._stack.addWidget(self.add_panel)
        self._stack.addWidget(self.options_panel)

        self._ribbon.tab_changed.connect(self._stack.setCurrentIndex)
        self.add_panel.place_requested.connect(self.place_requested.emit)
        self.add_panel.imported.connect(self.imported.emit)
        self.options_panel.options_changed.connect(self.options_changed.emit)
        self.options_panel.size_changed.connect(self.size_changed.emit)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(self._ribbon)
        layout.addWidget(self._stack, 1)

    def select_category(self, category: str) -> None:
        """Activate a category in the Add items panel."""
        self.add_panel.select_category(category)

    def set_manual_items(self, items: list[MediaItem]) -> None:
        """Update the manual items shown in the Custom tab."""
        self.add_panel.set_manual_items(items)
