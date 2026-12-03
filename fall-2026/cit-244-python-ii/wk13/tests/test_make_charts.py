# test_make_charts.py - AssetVault (CIT 244 wk13)
# version: 0.9

"""Smoke tests for make_charts.py: charts are written as valid PNGs."""

import csv
from pathlib import Path

from inventory_store import load_inventory
from make_charts import benchmark_takeaway, boss_dashboard, scale_composition

PROVIDED = Path("provided.info/inventory.provided")


def _working_inventory(tmp_path):
    from convert_app import convert_paths

    paths = [str(PROVIDED / name) for name in
             ("Computers.csv", "Printers.csv", "Servers.csv")]
    convert_paths(paths, tmp_path / "inventory.json")
    return load_inventory(tmp_path / "inventory.json")


def _is_png(path: Path) -> bool:
    return path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_boss_dashboard_writes_png(tmp_path):
    inventory = _working_inventory(tmp_path)
    out = boss_dashboard(inventory, tmp_path / "boss.png")
    assert out.exists()
    assert _is_png(out)
    assert out.stat().st_size > 0


def test_scale_composition_writes_png(tmp_path):
    inventory = _working_inventory(tmp_path)
    out = scale_composition(inventory, tmp_path / "scale.png")
    assert out.exists()
    assert _is_png(out)


def test_benchmark_takeaway_writes_png(tmp_path):
    results = tmp_path / "bench.csv"
    with open(results, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "kind", "algorithm", "size", "key", "trial", "seconds", "found"])
        writer.writeheader()
        for size in (100, 500):
            writer.writerow({"kind": "sort", "algorithm": "timsort", "size": size,
                             "key": "asset_id", "trial": 0, "seconds": 0.001, "found": ""})
            writer.writerow({"kind": "sort", "algorithm": "bubble", "size": size,
                             "key": "asset_id", "trial": 0, "seconds": 0.5, "found": ""})
    out = benchmark_takeaway(results, tmp_path / "takeaway.png")
    assert out.exists()
    assert _is_png(out)
