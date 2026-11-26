# test_fixtures.py - AssetVault (CIT 244 wk13)
# version: 0.7

"""Exact-count tests for the frozen dirty fixtures and provided input safety."""

from pathlib import Path

import pytest

from convert_app import convert_paths
from generate_test_data import generate_tier, run

FIXTURES = Path("tests/fixtures")
PROVIDED = Path("provided.info/inventory.provided")


def _convert_one(tmp_path, fixture):
    out = tmp_path / f"{fixture}.inventory.json"
    inventory, report, _rejected = convert_paths([str(FIXTURES / fixture)], out)
    return inventory, report


# (fixture, expected attribute-value pairs)
_EXPECTED = {
    "duplicate_id.csv": {"valid": 1, "duplicate_asset_id": 1, "quarantined": 1},
    "duplicate_content.csv": {"valid": 1, "duplicate_record": 1, "quarantined": 1},
    "missing_required.csv": {"valid": 0, "missing_required": 1, "quarantined": 1},
    "bad_date.csv": {"valid": 1, "invalid_date": 1, "quarantined": 0},
    "bad_ip.csv": {"valid": 1, "invalid_ip": 1, "quarantined": 0},
    "unknown_type.csv": {"valid": 0, "unknown_asset_type": 1, "quarantined": 1},
    "mixed_type_casing.csv": {"valid": 2, "quarantined": 0},
    "empty.csv": {"rows_read": 0, "valid": 0},
    "header_only.csv": {"rows_read": 0, "valid": 0},
    "unexpected_columns.csv": {"valid": 1, "quarantined": 0},
    "extra_cells.csv": {"valid": 1, "extra_cells": 1},
    "all_problems.csv": {
        "valid": 3, "duplicate_asset_id": 1, "missing_required": 1,
        "invalid_date": 1, "quarantined": 2,
    },
    "lab_machines.csv": {"valid": 2, "category_detected": 1, "quarantined": 0},
}


@pytest.mark.parametrize("fixture,expected", sorted(_EXPECTED.items()))
def test_frozen_fixture_counts(tmp_path, fixture, expected):
    _inventory, report = _convert_one(tmp_path, fixture)
    for attribute, value in expected.items():
        assert getattr(report, attribute) == value, (
            f"{fixture}: report.{attribute} = {getattr(report, attribute)}, expected {value}"
        )


def test_frozen_fixture_lab_machines_records_detected_type(tmp_path):
    inventory, report = _convert_one(tmp_path, "lab_machines.csv")
    assert inventory.meta["detected_types"] == {"lab_machines.csv": "computer"}
    assert report.category_detected == 1
    for record in inventory.assets.values():
        assert record["asset_type"] == "computer"


def test_all_frozen_fixtures_exist():
    for fixture in _EXPECTED:
        assert (FIXTURES / fixture).exists()


def test_provided_files_exact_counts(tmp_path):
    paths = [str(PROVIDED / "Computers.csv"), str(PROVIDED / "Printers.csv"),
             str(PROVIDED / "Servers.csv")]
    inventory, report, _rejected = convert_paths(paths, tmp_path / "inventory.json")
    assert report.valid == 15
    assert report.quarantined == 0
    assert inventory.record_count() == 15
    assert inventory.meta["counts_by_type"] == {"computer": 5, "printer": 5, "server": 5}


def test_generated_small_set_exact_counts(tmp_path):
    run("small", None, None, str(tmp_path), 244)
    for name in ("Computers.csv", "Printers.csv", "Servers.csv"):
        path = tmp_path / "small" / name
        assert len(list(path.read_text().splitlines())) == 501


def test_converter_never_writes_to_provided(tmp_path):
    snapshots = {}
    for name in ("Computers.csv", "Printers.csv", "Servers.csv"):
        snapshots[name] = (PROVIDED / name).read_bytes()

    paths = [str(PROVIDED / name) for name in snapshots]
    convert_paths(paths, tmp_path / "inventory.json")

    for name, before in snapshots.items():
        assert (PROVIDED / name).read_bytes() == before, f"{name} changed"


def test_generate_tier_determinism_across_seed(tmp_path):
    first = tmp_path / "a"
    second = tmp_path / "b"
    generate_tier(first, "computer", 50, 244)
    generate_tier(second, "computer", 50, 244)
    assert (first / "Computers.csv").read_bytes() == (second / "Computers.csv").read_bytes()
