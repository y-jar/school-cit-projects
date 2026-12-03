# test_gui_app.py - AssetVault (CIT 244 wk13)
# version: 0.5

"""Tests for gui_app.py pure helpers (no window required)."""

from gui_app import details_summary


def test_details_summary_computer():
    record = {
        "asset_type": "computer",
        "details": {"os": "Windows 11", "cpu": "Intel i7-11700", "ram_gb": 16, "storage_gb": 512},
    }
    summary = details_summary(record)
    assert "Windows 11" in summary
    assert "16 GB RAM" in summary
    assert "512 GB storage" in summary


def test_details_summary_printer():
    record = {
        "asset_type": "printer",
        "details": {
            "ip_address": "10.10.1.15",
            "printer_type": "Laser",
            "toner_model": "148A",
            "network_port": "SW-01-12",
            "is_color": False,
            "is_networked": True,
            "page_count": 3200,
        },
    }
    summary = details_summary(record)
    assert "Laser" in summary
    assert "3200 pages/mo" in summary


def test_details_summary_empty_details():
    record = {"asset_type": "server", "details": {}}
    assert details_summary(record) == ""
