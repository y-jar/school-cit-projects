# test_inventory_store.py - AssetVault (CIT 244 wk13)
# version: 0.4

"""Tests for inventory_store.py: Inventory object and JSON round-trip."""

import json

import pytest

from inventory_store import Inventory, InventoryError, load_inventory, save_inventory


def _sample_record(asset_id="PC1001", asset_type="computer"):
    return {
        "asset_id": asset_id,
        "asset_type": asset_type,
        "hostname_or_name": "Dell OptiPlex 7090",
        "manufacturer": "Dell",
        "model": "OptiPlex 7090",
        "serial_number": "DL7090A123",
        "department": None,
        "location": "MATH101",
        "status": "active",
        "purchase_date": "2024-03-15",
        "warranty_end": None,
        "assigned_to": "John Smith",
        "details": {"os": "Windows 11", "cpu": "Intel i7", "ram_gb": 16, "storage_gb": 512},
        "source_file": "Computers.csv",
        "source_line": 2,
        "imported_at": "2026-11-25T19:04:00Z",
    }


def test_inventory_add_and_remove():
    inventory = Inventory()
    assert inventory.add_record(_sample_record("PC1001")) is True
    assert inventory.add_record(_sample_record("PC1001")) is False
    assert inventory.record_count() == 1
    assert inventory.remove_record("PC1001") is True
    assert inventory.remove_record("PC1001") is False
    assert inventory.record_count() == 0


def test_save_and_load_round_trip(tmp_path):
    inventory = Inventory()
    inventory.add_record(_sample_record("PC1001"))
    inventory.add_record(_sample_record("PR2001", "printer"))
    path = save_inventory(inventory, tmp_path / "inventory.json")

    loaded = load_inventory(path)
    assert loaded.record_count() == 2
    assert loaded.order == ["PC1001", "PR2001"]
    assert set(loaded.assets.keys()) == {"PC1001", "PR2001"}
    assert loaded.assets["PC1001"]["details"]["ram_gb"] == 16


def test_save_sets_meta_record_count(tmp_path):
    inventory = Inventory()
    inventory.add_record(_sample_record())
    path = save_inventory(inventory, tmp_path / "inventory.json")
    data = json.loads(path.read_text())
    assert data["schema_version"] == 1
    assert data["meta"]["record_count"] == 1


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(InventoryError):
        load_inventory(tmp_path / "nope.json")


def test_load_malformed_json_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{ not json")
    with pytest.raises(InventoryError):
        load_inventory(path)


def test_load_mismatched_keys_and_order_raises(tmp_path):
    path = tmp_path / "mismatch.json"
    path.write_text(json.dumps({
        "schema_version": 1,
        "assets": {"PC1001": {}},
        "order": ["PC9999"],
        "meta": {},
    }))
    with pytest.raises(InventoryError):
        load_inventory(path)


def test_load_duplicate_order_raises(tmp_path):
    path = tmp_path / "duporder.json"
    path.write_text(json.dumps({
        "schema_version": 1,
        "assets": {"PC1001": {}},
        "order": ["PC1001", "PC1001"],
        "meta": {},
    }))
    with pytest.raises(InventoryError):
        load_inventory(path)
