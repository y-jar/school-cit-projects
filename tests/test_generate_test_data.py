# test_generate_test_data.py - AssetVault (CIT 244 wk13)
# version: 0.3

"""Tests for generate_test_data.py: counts, headers, determinism, fixtures."""

import csv
from pathlib import Path

from generate_test_data import (
    COMPUTER_HEADER,
    PRINTER_HEADER,
    SERVER_HEADER,
    generate_fixtures,
    generate_tier,
    run,
)

PROVIDED = Path("provided.info/inventory.provided")


def test_generate_tier_writes_500_rows():
    out = Path("/tmp/opencode/gen_tier_test")
    path = generate_tier(out, "computer", 500, 244)
    rows = list(csv.reader(open(path, newline="")))
    assert len(rows) == 501
    assert rows[0] == COMPUTER_HEADER


def test_headers_match_provided():
    expectations = {
        "computer": PROVIDED / "Computers.csv",
        "printer": PROVIDED / "Printers.csv",
        "server": PROVIDED / "Servers.csv",
    }
    headers = {
        "computer": COMPUTER_HEADER,
        "printer": PRINTER_HEADER,
        "server": SERVER_HEADER,
    }
    for asset_type, provided_path in expectations.items():
        provided_header = list(csv.reader(open(provided_path, newline="")))[0]
        assert provided_header == headers[asset_type]


def test_small_preset_produces_three_files(tmp_path):
    run("small", None, None, str(tmp_path), 244)
    for name in ("Computers.csv", "Printers.csv", "Servers.csv"):
        path = tmp_path / "small" / name
        assert path.exists()
        rows = list(csv.reader(open(path, newline="")))
        assert len(rows) == 501


def test_benchmark_preset_total_is_5000(tmp_path):
    run("benchmark", None, None, str(tmp_path), 244)
    total = 0
    for name in ("Computers.csv", "Printers.csv", "Servers.csv"):
        path = tmp_path / "benchmark" / name
        total += len(list(csv.reader(open(path, newline=""))) ) - 1
    assert total == 5000


def test_same_seed_is_deterministic(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"
    run("small", None, None, str(first), 244)
    run("small", None, None, str(second), 244)
    for name in ("Computers.csv", "Printers.csv", "Servers.csv"):
        assert (first / "small" / name).read_bytes() == (second / "small" / name).read_bytes()


def test_different_seed_changes_output(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"
    run("small", None, "computer", str(first), 244)
    run("small", None, "computer", str(second), 999)
    assert (first / "small" / "Computers.csv").read_bytes() != (
        second / "small" / "Computers.csv"
    ).read_bytes()


def test_fixtures_tier_creates_thirteen_files(tmp_path):
    written = generate_fixtures(tmp_path / "fixtures")
    assert len(written) == 13
    for path in written:
        assert path.exists()


def test_empty_fixture_is_zero_bytes(tmp_path):
    generate_fixtures(tmp_path / "fixtures")
    assert (tmp_path / "fixtures" / "empty.csv").stat().st_size == 0


def test_header_only_fixture_has_one_line(tmp_path):
    generate_fixtures(tmp_path / "fixtures")
    text = (tmp_path / "fixtures" / "header_only.csv").read_text()
    assert len(text.splitlines()) == 1


def test_duplicate_id_fixture_shares_tag(tmp_path):
    generate_fixtures(tmp_path / "fixtures")
    rows = list(csv.reader(open(tmp_path / "fixtures" / "duplicate_id.csv", newline="")))
    data_rows = rows[1:]
    assert len(data_rows) == 2
    assert data_rows[0][0] == data_rows[1][0] == "DUP001"


def test_extra_cells_fixture_row_is_wider(tmp_path):
    generate_fixtures(tmp_path / "fixtures")
    rows = list(csv.reader(open(tmp_path / "fixtures" / "extra_cells.csv", newline="")))
    header_width = len(rows[0])
    assert len(rows[1]) == header_width + 1
