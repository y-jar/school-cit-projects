# inventory_store.py - AssetVault (CIT 244 wk13)
# version: 0.4

"""JSON persistence for the AssetVault inventory.

Author: Jones Park.

This module owns the portable inventory file: an ``Inventory`` object that
holds ``assets`` (a dict keyed by ``asset_id``), ``order`` (the import
order), and ``meta``, plus the save and load functions. Save writes the psd
section 5.3 shape; load round-trips it and raises ``InventoryError`` on a
mismatched or malformed file instead of crashing.

Usage:
    from inventory_store import Inventory, save_inventory, load_inventory

    inventory = Inventory()
    save_inventory(inventory, "data/inventory.json")
    loaded = load_inventory("data/inventory.json")
"""

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# BUILD ROLE: this is the single persistence layer. The GUI and benchmark
# app use it; they do not read or write JSON directly.
# DELIVER ROLE: section 5.3 of the psd is implemented here.

SCHEMA_VERSION = 1


class InventoryError(Exception):
    """Raised when a saved inventory file is malformed or inconsistent."""


@dataclass
class Inventory:
    """The in-memory inventory: a dict keyed by asset_id plus an order list."""

    assets: dict = field(default_factory=dict)
    order: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    def add_record(self, record: dict) -> bool:
        """Add one record. Returns False when the asset_id already exists."""
        asset_id = record.get("asset_id")
        if asset_id in self.assets:
            return False
        self.assets[asset_id] = record
        self.order.append(asset_id)
        return True

    def remove_record(self, asset_id: str) -> bool:
        """Remove one record by asset_id. Returns False when absent."""
        if asset_id not in self.assets:
            return False
        del self.assets[asset_id]
        if asset_id in self.order:
            self.order.remove(asset_id)
        return True

    def record_count(self) -> int:
        return len(self.assets)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save_inventory(inventory: Inventory, path: str | Path) -> Path:
    """Write the inventory to JSON in the psd section 5.3 shape."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    meta = dict(inventory.meta)
    meta["record_count"] = inventory.record_count()

    data = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": _utc_now(),
        "meta": meta,
        "assets": inventory.assets,
        "order": list(inventory.order),
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
    return path


def load_inventory(path: str | Path) -> Inventory:
    """Load an inventory JSON and validate its shape.

    Raises ``InventoryError`` when the file is missing, unparseable, or its
    ``assets`` keys and ``order`` values do not agree.
    """
    path = Path(path)
    if not path.exists():
        raise InventoryError(f"inventory file not found: {path}")

    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as error:
        raise InventoryError(f"inventory file is not valid JSON: {error}") from error

    assets = data.get("assets")
    order = data.get("order")
    if not isinstance(assets, dict) or not isinstance(order, list):
        raise InventoryError("inventory file must have 'assets' dict and 'order' list")

    asset_keys = set(assets.keys())
    order_keys = set(order)
    if asset_keys != order_keys:
        raise InventoryError("inventory 'assets' keys and 'order' values do not match")
    if len(order) != len(order_keys):
        raise InventoryError("inventory 'order' contains duplicate entries")

    return Inventory(
        assets=assets,
        order=list(order),
        meta=data.get("meta", {}),
    )
