# test_convert_app.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Tests for convert_app.py: provided conversion and dirty fixture counts."""

import csv
from pathlib import Path

from convert_app import convert_paths, detect_file_types, detect_type_from_signature
from generate_test_data import generate_fixtures
from inventory_store import load_inventory

PROVIDED = Path("provided.info/inventory.provided")


def _provided_paths():
    return [
        str(PROVIDED / "Computers.csv"),
        str(PROVIDED / "Printers.csv"),
        str(PROVIDED / "Servers.csv"),
    ]


def test_provided_files_convert_to_15_records(tmp_path):
    out = tmp_path / "inventory.json"
    inventory, report, _rejected = convert_paths(_provided_paths(), out)
    assert inventory.record_count() == 15
    assert report.valid == 15
    assert report.quarantined == 0
    assert inventory.meta["counts_by_type"] == {"computer": 5, "printer": 5, "server": 5}
    assert out.exists()
    loaded = load_inventory(out)
    assert loaded.record_count() == 15


def test_provided_files_write_empty_rejected(tmp_path):
    out = tmp_path / "inventory.json"
    convert_paths(_provided_paths(), out)
    rejected = tmp_path / "rejected_rows.csv"
    assert rejected.exists()
    rows = list(csv.reader(open(rejected, newline="")))
    assert len(rows) == 1  # header only
    assert rows[0][-3:] == ["_errors", "_source_file", "_source_line"]


def _convert_fixture(tmp_path, name):
    generate_fixtures(tmp_path / "fixtures")
    out = tmp_path / f"{name}.inventory.json"
    inventory, report, _rejected = convert_paths(
        [str(tmp_path / "fixtures" / name)], out
    )
    return inventory, report


def _fixture_report(tmp_path, name):
    return _convert_fixture(tmp_path, name)[1]


def test_fixture_duplicate_id(tmp_path):
    report = _fixture_report(tmp_path, "duplicate_id.csv")
    assert report.valid == 1
    assert report.duplicate_asset_id == 1
    assert report.quarantined == 1


def test_fixture_duplicate_content(tmp_path):
    report = _fixture_report(tmp_path, "duplicate_content.csv")
    assert report.valid == 1
    assert report.duplicate_record == 1
    assert report.quarantined == 1


def test_fixture_missing_required(tmp_path):
    report = _fixture_report(tmp_path, "missing_required.csv")
    assert report.valid == 0
    assert report.missing_required == 1
    assert report.quarantined == 1


def test_fixture_bad_date(tmp_path):
    report = _fixture_report(tmp_path, "bad_date.csv")
    assert report.valid == 1
    assert report.invalid_date == 1
    assert report.quarantined == 0


def test_fixture_bad_ip(tmp_path):
    report = _fixture_report(tmp_path, "bad_ip.csv")
    assert report.valid == 1
    assert report.invalid_ip == 1
    assert report.quarantined == 0


def test_fixture_unknown_type(tmp_path):
    report = _fixture_report(tmp_path, "unknown_type.csv")
    assert report.valid == 0
    assert report.unknown_asset_type == 1
    assert report.quarantined == 1


def test_fixture_mixed_type_casing(tmp_path):
    inventory, report = _convert_fixture(tmp_path, "mixed_type_casing.csv")
    assert report.valid == 2
    assert report.quarantined == 0
    assert {record["asset_type"] for record in inventory.assets.values()} == {"server"}


def test_fixture_empty(tmp_path):
    report = _fixture_report(tmp_path, "empty.csv")
    assert report.files_read == 1
    assert report.rows_read == 0
    assert report.valid == 0


def test_fixture_header_only(tmp_path):
    report = _fixture_report(tmp_path, "header_only.csv")
    assert report.rows_read == 0
    assert report.valid == 0


def test_fixture_unexpected_columns(tmp_path):
    inventory, report = _convert_fixture(tmp_path, "unexpected_columns.csv")
    assert report.valid == 1
    assert report.quarantined == 0
    assert inventory.assets["PC9401"]["location"] is None


def test_fixture_extra_cells(tmp_path):
    report = _fixture_report(tmp_path, "extra_cells.csv")
    assert report.valid == 1
    assert report.extra_cells == 1


def test_fixture_all_problems(tmp_path):
    report = _fixture_report(tmp_path, "all_problems.csv")
    assert report.rows_read == 5
    assert report.valid == 3
    assert report.duplicate_asset_id == 1
    assert report.missing_required == 1
    assert report.invalid_date == 1
    assert report.quarantined == 2


def test_detect_signature_near_miss_computer():
    header = ["AssetTag", "Manufacturer", "Model", "SerialNumber", "CPU",
              "RAM_GB", "OperatingSystem", "Location", "AssignedTo", "PurchaseDate"]
    assert detect_type_from_signature(header) == "computer"


def test_detect_signature_unknown():
    assert detect_type_from_signature(["FieldA", "FieldB"]) is None


def test_detect_file_types_unknown(tmp_path):
    generate_fixtures(tmp_path / "fixtures")
    types = detect_file_types([str(tmp_path / "fixtures" / "unknown_type.csv")])
    assert types == {"unknown_type.csv": None}
