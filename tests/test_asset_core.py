# test_asset_core.py - AssetVault (CIT 244 wk13)
# version: 0.2

"""Tests for asset_core.py: schema, normalization, validation, collisions."""

import csv
from pathlib import Path

import pytest

from asset_core import (
    ASSET_TYPES,
    BASE_FIELDS,
    RECORD_KEYS,
    STATUS_VALUES,
    TYPE_DETAIL_FIELDS,
    ImportReport,
    build_record,
    merge_records,
    normalize_asset_id,
    normalize_asset_type,
    normalize_role,
    normalize_status,
    normalize_text,
    parse_bool,
    parse_date,
    parse_int,
    parse_ip,
    record_fingerprint,
    storage_tb_to_gb,
    validate_record,
)

PROVIDED = Path("provided.info/inventory.provided")


# --- schema constants ------------------------------------------------------

def test_base_fields_match_psd():
    assert BASE_FIELDS == (
        "asset_id",
        "asset_type",
        "hostname_or_name",
        "manufacturer",
        "model",
        "serial_number",
        "department",
        "location",
        "status",
        "purchase_date",
        "warranty_end",
        "assigned_to",
    )


def test_asset_types_and_status_values():
    assert ASSET_TYPES == ("computer", "printer", "server")
    assert STATUS_VALUES == ("active", "in-stock", "maintenance", "retired")


def test_type_detail_fields_match_psd():
    assert TYPE_DETAIL_FIELDS == {
        "computer": ("os", "cpu", "ram_gb", "storage_gb"),
        "printer": (
            "ip_address",
            "printer_type",
            "toner_model",
            "network_port",
            "is_color",
            "is_networked",
            "page_count",
        ),
        "server": (
            "ip_address",
            "os",
            "cpu",
            "cpu_cores",
            "ram_gb",
            "storage_gb",
            "rack_unit",
            "role",
        ),
    }


# --- normalize_asset_type --------------------------------------------------

@pytest.mark.parametrize(
    "value,expected",
    [
        ("computer", "computer"),
        ("Computers", "computer"),
        ("PC", "computer"),
        ("pcs", "computer"),
        ("Workstation", "computer"),
        ("desktop", "computer"),
        ("LAPTOP", "computer"),
        ("printer", "printer"),
        ("Printers", "printer"),
        ("server", "server"),
        ("SERVERS", "server"),
        ("SRV", "server"),
        ("srvr", "server"),
        ("  computer  ", "computer"),
        ("network device", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_asset_type(value, expected):
    assert normalize_asset_type(value) == expected


# --- normalize_text / normalize_asset_id -----------------------------------

def test_normalize_text_trims_and_collapses():
    assert normalize_text("  Dell   OptiPlex  ") == "Dell OptiPlex"


def test_normalize_text_empty_becomes_none():
    assert normalize_text("") is None
    assert normalize_text("   ") is None
    assert normalize_text(None) is None


def test_normalize_asset_id_trims():
    assert normalize_asset_id("  PC1001  ") == "PC1001"


def test_normalize_asset_id_empty_becomes_none():
    assert normalize_asset_id("") is None
    assert normalize_asset_id(None) is None


# --- normalize_status / normalize_role -------------------------------------

@pytest.mark.parametrize(
    "value,expected",
    [
        ("active", "active"),
        ("in use", "active"),
        ("deployed", "active"),
        ("in stock", "in-stock"),
        ("spare", "in-stock"),
        ("maintenance", "maintenance"),
        ("repair", "maintenance"),
        ("retired", "retired"),
        ("disposed", "retired"),
        (None, "active"),
        ("bogus", "active"),
    ],
)
def test_normalize_status(value, expected):
    assert normalize_status(value) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("Yes", "virtualization_host"),
        ("true", "virtualization_host"),
        ("1", "virtualization_host"),
        ("No", "standalone"),
        ("false", "standalone"),
        ("0", "standalone"),
        ("maybe", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_role(value, expected):
    assert normalize_role(value) == expected


# --- parse_date ------------------------------------------------------------

def test_parse_date_iso():
    errors = []
    assert parse_date("2024-03-15", "purchase_date", errors) == "2024-03-15"
    assert errors == []


def test_parse_date_slash_is_month_first():
    errors = []
    assert parse_date("03/15/2024", "purchase_date", errors) == "2024-03-15"
    assert errors == []


def test_parse_date_day_month_name():
    errors = []
    assert parse_date("15-Mar-2024", "purchase_date", errors) == "2024-03-15"
    assert errors == []


def test_parse_date_invalid_records_error():
    errors = []
    assert parse_date("2024-13-40", "purchase_date", errors) is None
    assert errors == ["invalid_date:purchase_date"]


def test_parse_date_empty_is_none_without_error():
    errors = []
    assert parse_date("", "purchase_date", errors) is None
    assert errors == []


# --- parse_ip --------------------------------------------------------------

def test_parse_ip_valid_canonical():
    errors = []
    assert parse_ip("10.10.1.15", "ip_address", errors) == "10.10.1.15"
    assert errors == []


def test_parse_ip_invalid_records_error():
    errors = []
    assert parse_ip("999.1.1.1", "ip_address", errors) is None
    assert errors == ["invalid_ip:ip_address"]


def test_parse_ip_empty_is_none():
    errors = []
    assert parse_ip("", "ip_address", errors) is None
    assert errors == []


# --- parse_int -------------------------------------------------------------

def test_parse_int_valid():
    errors = []
    assert parse_int("16", "ram_gb", errors) == 16
    assert errors == []


@pytest.mark.parametrize("value", ["16.0", "16 GB", "True", "abc", "-5"])
def test_parse_int_invalid(value):
    errors = []
    assert parse_int(value, "ram_gb", errors) is None
    assert errors == ["invalid_number:ram_gb"]


def test_parse_int_empty_is_none():
    errors = []
    assert parse_int("", "ram_gb", errors) is None
    assert errors == []


# --- parse_bool ------------------------------------------------------------

@pytest.mark.parametrize("value", ["yes", "true", "1", "y", "YES", "True"])
def test_parse_bool_true(value):
    errors = []
    assert parse_bool(value, "is_color", errors) is True
    assert errors == []


@pytest.mark.parametrize("value", ["no", "false", "0", "n"])
def test_parse_bool_false(value):
    errors = []
    assert parse_bool(value, "is_color", errors) is False
    assert errors == []


def test_parse_bool_invalid_records_error():
    errors = []
    assert parse_bool("maybe", "is_color", errors) is None
    assert errors == ["invalid_boolean:is_color"]


# --- storage_tb_to_gb ------------------------------------------------------

def test_storage_tb_to_gb_whole():
    errors = []
    assert storage_tb_to_gb("4", errors) == 4096
    assert errors == []


def test_storage_tb_to_gb_fractional_rounds():
    errors = []
    assert storage_tb_to_gb("1.5", errors) == 1536
    assert errors == []


def test_storage_tb_to_gb_invalid_records_error():
    errors = []
    assert storage_tb_to_gb("lots", errors) is None
    assert errors == ["invalid_number:storage_gb"]


# --- build_record ----------------------------------------------------------

def _computer_row():
    return {
        "AssetTag": "PC1001",
        "Manufacturer": "Dell",
        "Model": "OptiPlex 7090",
        "SerialNumber": "DL7090A123",
        "CPU": "Intel i7-11700",
        "RAM_GB": "16",
        "Storage_GB": "512",
        "OperatingSystem": "Windows 11",
        "Location": "MATH101",
        "AssignedTo": "John Smith",
        "PurchaseDate": "2024-03-15",
    }


def test_build_record_computer():
    record, errors = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    assert errors == []
    assert set(record.keys()) == set(RECORD_KEYS)
    assert record["asset_id"] == "PC1001"
    assert record["asset_type"] == "computer"
    assert record["hostname_or_name"] == "Dell OptiPlex 7090"
    assert record["manufacturer"] == "Dell"
    assert record["model"] == "OptiPlex 7090"
    assert record["serial_number"] == "DL7090A123"
    assert record["department"] is None
    assert record["location"] == "MATH101"
    assert record["status"] == "active"
    assert record["purchase_date"] == "2024-03-15"
    assert record["warranty_end"] is None
    assert record["assigned_to"] == "John Smith"
    assert record["details"] == {
        "os": "Windows 11",
        "cpu": "Intel i7-11700",
        "ram_gb": 16,
        "storage_gb": 512,
    }
    assert record["source_file"] == "Computers.csv"
    assert record["source_line"] == 2
    assert record["imported_at"] == "2026-11-23T19:04:00Z"


def test_build_record_printer_derived_fields():
    row = {
        "AssetTag": "PR2001",
        "Manufacturer": "HP",
        "Model": "Color LaserJet M404",
        "SerialNumber": "HPM404001",
        "IPAddress": "10.10.1.15",
        "PrinterType": "Laser",
        "TonerModel": "148A",
        "Location": "LIB201",
        "NetworkPort": "SW-01-12",
        "MonthlyPageCount": "3200",
    }
    record, errors = build_record(row, "printer", "Printers.csv", 2, "2026-11-23T19:04:00Z")
    assert errors == []
    details = record["details"]
    assert details["ip_address"] == "10.10.1.15"
    assert details["printer_type"] == "Laser"
    assert details["toner_model"] == "148A"
    assert details["network_port"] == "SW-01-12"
    assert details["is_color"] is True
    assert details["is_networked"] is True
    assert details["page_count"] == 3200


def test_build_record_server_storage_converted():
    row = {
        "AssetTag": "SV3001",
        "Manufacturer": "Dell",
        "Model": "PowerEdge R740",
        "SerialNumber": "DLR740001",
        "CPU": "Intel Xeon Silver 4210",
        "RAM_GB": "64",
        "Storage_TB": "4",
        "OperatingSystem": "Windows Server 2022",
        "IPAddress": "192.168.1.10",
        "Rack": "Rack-A1",
        "VirtualizationHost": "Yes",
        "WarrantyExpiration": "2028-05-31",
    }
    counters = {}
    record, errors = build_record(row, "server", "Servers.csv", 2, "2026-11-23T19:04:00Z", counters)
    assert errors == []
    details = record["details"]
    assert details["storage_gb"] == 4096
    assert details["cpu_cores"] is None
    assert details["role"] == "virtualization_host"
    assert details["rack_unit"] == "Rack-A1"
    assert record["warranty_end"] == "2028-05-31"
    assert record["location"] is None
    assert counters["storage_converted"] == 1


def test_build_record_counts_slash_date():
    row = _computer_row()
    row["PurchaseDate"] = "03/15/2024"
    counters = {}
    record, errors = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z", counters)
    assert record["purchase_date"] == "2024-03-15"
    assert counters["slash_dates"] == 1


# --- validate_record -------------------------------------------------------

def test_validate_record_accepts_valid_record():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    assert validate_record(record) == []


def test_validate_record_missing_asset_id():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    record["asset_id"] = None
    assert "missing_required" in validate_record(record)


def test_validate_record_unknown_type():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    record["asset_type"] = "router"
    assert "unknown_asset_type" in validate_record(record)


def test_validate_record_missing_detail_key():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    del record["details"]["ram_gb"]
    assert "missing_detail_key:ram_gb" in validate_record(record)


def test_validate_record_unexpected_detail_key():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    record["details"]["extra"] = 1
    assert "unexpected_field:extra" in validate_record(record)


def test_validate_record_bad_ip():
    record, _ = build_record(_computer_row(), "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    record["asset_type"] = "printer"
    record["details"] = {
        "ip_address": "999.1.1.1",
        "printer_type": "Laser",
        "toner_model": None,
        "network_port": None,
        "is_color": False,
        "is_networked": False,
        "page_count": 1,
    }
    assert "invalid_ip:ip_address" in validate_record(record)


# --- record_fingerprint ----------------------------------------------------

def test_record_fingerprint_ignores_asset_id_and_provenance():
    row = _computer_row()
    record_a, _ = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    row["AssetTag"] = "PC9999"
    record_b, _ = build_record(row, "computer", "Computers.csv", 99, "2026-11-23T20:00:00Z")
    assert record_fingerprint(record_a) == record_fingerprint(record_b)


# --- merge_records ---------------------------------------------------------

def test_merge_records_first_wins():
    existing = {}
    row = _computer_row()
    first, _ = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    second, _ = build_record(row, "computer", "Printers.csv", 2, "2026-11-23T19:04:00Z")
    accepted, report = merge_records(existing, [(first, []), (second, [])])
    assert len(accepted) == 1
    assert report.valid == 1
    assert report.duplicate_asset_id == 1
    assert report.quarantined == 1
    assert "PC1001".casefold() in existing


def test_merge_records_duplicate_content():
    existing = {}
    row = _computer_row()
    first, _ = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    row["AssetTag"] = "PC9999"
    second, _ = build_record(row, "computer", "Printers.csv", 2, "2026-11-23T19:04:00Z")
    accepted, report = merge_records(existing, [(first, []), (second, [])])
    assert len(accepted) == 1
    assert report.valid == 1
    assert report.duplicate_record == 1


def test_merge_records_missing_asset_id():
    existing = {}
    row = _computer_row()
    row["AssetTag"] = ""
    record, _ = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    accepted, report = merge_records(existing, [(record, [])])
    assert accepted == []
    assert report.missing_required == 1
    assert report.quarantined == 1


def test_merge_records_accumulates_field_errors():
    existing = {}
    row = _computer_row()
    row["RAM_GB"] = "not-a-number"
    record, errors = build_record(row, "computer", "Computers.csv", 2, "2026-11-23T19:04:00Z")
    assert errors == ["invalid_number:ram_gb"]
    accepted, report = merge_records(existing, [(record, errors)])
    assert len(accepted) == 1
    assert report.invalid_number == 1


def test_import_report_error_code_suffix_stripped():
    report = ImportReport()
    report.record_error("invalid_date:purchase_date")
    assert report.invalid_date == 1


# --- provided CSV mapping --------------------------------------------------

@pytest.mark.parametrize("name,asset_type", [("Computers", "computer"), ("Printers", "printer"), ("Servers", "server")])
def test_provided_csv_maps_with_exact_keys(name, asset_type):
    rows = list(csv.DictReader(open(PROVIDED / f"{name}.csv", newline="")))
    assert len(rows) == 5
    for index, row in enumerate(rows):
        record, errors = build_record(
            row, asset_type, f"{name}.csv", index + 2, "2026-11-23T19:04:00Z"
        )
        assert set(record.keys()) == set(RECORD_KEYS)
        assert set(record["details"].keys()) == set(TYPE_DETAIL_FIELDS[asset_type])
        assert record["asset_type"] == asset_type
        assert record["asset_id"] is not None


def test_provided_servers_storage_converted():
    rows = list(csv.DictReader(open(PROVIDED / "Servers.csv", newline="")))
    counters = {}
    for index, row in enumerate(rows):
        record, errors = build_record(
            row, "server", "Servers.csv", index + 2, "2026-11-23T19:04:00Z", counters
        )
        assert errors == []
        assert record["details"]["storage_gb"] == round(float(row["Storage_TB"]) * 1024)
    assert counters["storage_converted"] == 5
