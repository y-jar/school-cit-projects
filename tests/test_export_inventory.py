# test_export_inventory.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Tests for export_inventory.py: CSV and SQL export round-trips."""

import csv
import json
import sqlite3
from pathlib import Path

from convert_app import convert_paths
from export_inventory import CSV_COLUMNS, export_csv, export_sql
from inventory_store import load_inventory

PROVIDED = Path("provided.info/inventory.provided")


def _provided_inventory(tmp_path):
    paths = [str(PROVIDED / name) for name in
             ("Computers.csv", "Printers.csv", "Servers.csv")]
    convert_paths(paths, tmp_path / "inventory.json")
    return load_inventory(tmp_path / "inventory.json")


def test_export_csv_round_trip(tmp_path):
    inventory = _provided_inventory(tmp_path)
    out = tmp_path / "export.csv"
    export_csv(inventory, out)
    rows = list(csv.DictReader(open(out, newline="")))
    assert len(rows) == 15
    assert "asset_id" in rows[0]
    assert {row["asset_id"] for row in rows} == set(inventory.order)


def test_export_sql_executes_in_sqlite(tmp_path):
    inventory = _provided_inventory(tmp_path)
    out = tmp_path / "export.sql"
    export_sql(inventory, out)
    connection = sqlite3.connect(":memory:")
    connection.executescript(out.read_text())
    count = connection.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
    assert count == 15
    detail_row = connection.execute(
        "SELECT details FROM assets WHERE asset_id = 'PC1001'").fetchone()[0]
    details = json.loads(detail_row)
    assert details["ram_gb"] == 16


def test_csv_columns_cover_base_detail_and_provenance():
    assert CSV_COLUMNS[0] == "asset_id"
    assert "source_file" in CSV_COLUMNS
    assert "os" in CSV_COLUMNS
    assert "ip_address" in CSV_COLUMNS
