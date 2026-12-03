# export_inventory.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Export an AssetVault inventory to CSV or a portable SQL script.

Author: Jones Park.

This module writes the unified inventory to a flat CSV (base fields plus
detail keys plus provenance) or to a SQLite-dialect SQL script (CREATE TABLE
plus INSERT statements). The SQL script is a portable artifact, not a
database: AssetVault never stores data in a database at runtime.

Usage:
    python3 export_inventory.py data/inventory.json --format csv --out inventory.csv
    python3 export_inventory.py data/inventory.json --format sql --out inventory.sql
"""

import argparse
import csv
import json
from pathlib import Path

from asset_core import ASSET_TYPES, BASE_FIELDS, PROVENANCE_FIELDS, TYPE_DETAIL_FIELDS
from inventory_store import load_inventory

# BUILD ROLE: export is a persistence concern. It reads the inventory and
# writes foreign formats; it never changes the inventory.
# DELIVER ROLE: the export feature Jar asked for in stage 9.

DETAIL_KEY_ORDER = tuple(
    dict.fromkeys(
        key for asset_type in ASSET_TYPES for key in TYPE_DETAIL_FIELDS[asset_type]
    )
)

CSV_COLUMNS = list(BASE_FIELDS) + list(DETAIL_KEY_ORDER) + list(PROVENANCE_FIELDS)

_SQL_COLUMNS = [
    "asset_id", "asset_type", "hostname_or_name", "manufacturer", "model",
    "serial_number", "department", "location", "status", "purchase_date",
    "warranty_end", "assigned_to", "details", "source_file", "source_line",
    "imported_at",
]


def _record_rows(inventory) -> list[list]:
    """Flatten the inventory into rows in import order."""
    rows = []
    for asset_id in inventory.order:
        record = inventory.assets[asset_id]
        details = record.get("details") or {}
        row = [record.get(field) for field in BASE_FIELDS]
        row.extend(details.get(key) for key in DETAIL_KEY_ORDER)
        row.extend(record.get(field) for field in PROVENANCE_FIELDS)
        rows.append(row)
    return rows


def export_csv(inventory, path: str | Path) -> Path:
    """Write the inventory as a flat CSV."""
    path = Path(path)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(CSV_COLUMNS)
        for row in _record_rows(inventory):
            writer.writerow(["" if value is None else value for value in row])
    return path


def _sql_literal(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, int):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def export_sql(inventory, path: str | Path) -> Path:
    """Write the inventory as a SQLite-dialect SQL script."""
    path = Path(path)
    columns = ", ".join(_SQL_COLUMNS)
    lines = [
        "CREATE TABLE assets (",
        "  asset_id TEXT PRIMARY KEY,",
        "  asset_type TEXT,",
        "  hostname_or_name TEXT,",
        "  manufacturer TEXT,",
        "  model TEXT,",
        "  serial_number TEXT,",
        "  department TEXT,",
        "  location TEXT,",
        "  status TEXT,",
        "  purchase_date TEXT,",
        "  warranty_end TEXT,",
        "  assigned_to TEXT,",
        "  details TEXT,",
        "  source_file TEXT,",
        "  source_line INTEGER,",
        "  imported_at TEXT",
        ");",
        "",
    ]
    for asset_id in inventory.order:
        record = inventory.assets[asset_id]
        details = json.dumps(record.get("details") or {}, ensure_ascii=False)
        values = [
            record.get("asset_id"),
            record.get("asset_type"),
            record.get("hostname_or_name"),
            record.get("manufacturer"),
            record.get("model"),
            record.get("serial_number"),
            record.get("department"),
            record.get("location"),
            record.get("status"),
            record.get("purchase_date"),
            record.get("warranty_end"),
            record.get("assigned_to"),
            details,
            record.get("source_file"),
            record.get("source_line"),
            record.get("imported_at"),
        ]
        lines.append(f"INSERT INTO assets ({columns}) VALUES ({', '.join(_sql_literal(v) for v in values)});")

    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export an inventory to CSV or SQL.")
    parser.add_argument("inventory", help="path to the inventory JSON")
    parser.add_argument("--format", choices=["csv", "sql"], default="csv",
                        help="export format")
    parser.add_argument("--out", default=None, help="output path")
    args = parser.parse_args(argv)

    inventory = load_inventory(args.inventory)
    out_path = args.out or f"inventory_export.{args.format}"
    if args.format == "csv":
        export_csv(inventory, out_path)
    else:
        export_sql(inventory, out_path)
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
