"""Shared fixtures for the test suite."""

import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"

import pytest
from PySide6.QtWidgets import QApplication


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    """Create one offscreen QApplication for the whole session."""
    return QApplication.instance() or QApplication([])
