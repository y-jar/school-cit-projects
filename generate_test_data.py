# generate_test_data.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Deterministic synthetic CSV generator for AssetVault test data.

Author: Jones Park.

This module writes the small, benchmark, and dirty-fixture CSV tiers used
to exercise the converter, the GUI, and the benchmark app. It emits the
exact legacy headers from the provided files so the converter is tested
against the real column names. A fixed seed reproduces byte-identical
files.

Usage:
    python3 generate_test_data.py --preset all --seed 244
    python3 generate_test_data.py --preset small --count 500
    python3 generate_test_data.py --preset benchmark --count 5000
    python3 generate_test_data.py --preset fixtures
"""

import argparse
import csv
import random
from datetime import date
from pathlib import Path

# BUILD ROLE: these headers and pools are the deterministic source of
# generated data. They must stay byte-identical to the provided headers.
# DELIVER ROLE: section 7 of the psd is implemented here.

COMPUTER_HEADER = [
    "AssetTag", "Manufacturer", "Model", "SerialNumber", "CPU", "RAM_GB",
    "Storage_GB", "OperatingSystem", "Location", "AssignedTo", "PurchaseDate",
]

PRINTER_HEADER = [
    "AssetTag", "Manufacturer", "Model", "SerialNumber", "IPAddress",
    "PrinterType", "TonerModel", "Location", "NetworkPort", "MonthlyPageCount",
]

SERVER_HEADER = [
    "AssetTag", "Manufacturer", "Model", "SerialNumber", "CPU", "RAM_GB",
    "Storage_TB", "OperatingSystem", "IPAddress", "Rack", "VirtualizationHost",
    "WarrantyExpiration",
]

HEADERS = {
    "computer": COMPUTER_HEADER,
    "printer": PRINTER_HEADER,
    "server": SERVER_HEADER,
}

_COMPUTER_MANUFACTURERS = ["Dell", "HP", "Lenovo"]
_COMPUTER_MODELS = ["OptiPlex", "ThinkCentre", "EliteDesk", "ProDesk"]
_COMPUTER_CPUS = [
    "Intel i5-9500", "Intel i7-11700", "Intel i9-12900",
    "AMD Ryzen 5 5600", "AMD Ryzen 7 5800",
]
_COMPUTER_OS = ["Windows 11", "Windows 10"]
_COMPUTER_RAM = [8, 16, 32]
_COMPUTER_STORAGE = [256, 512, 1024]

_PRINTER_MANUFACTURERS = ["HP", "Brother", "Canon", "Epson"]
_PRINTER_MODELS = ["LaserJet", "HL-L", "imageCLASS", "WorkForce"]
_PRINTER_TYPES = ["Laser", "Inkjet", "Multifunction"]
_PRINTER_TONERS = ["148A", "148X", "T944", "057"]

_SERVER_MANUFACTURERS = ["Dell", "HPE", "Lenovo"]
_SERVER_MODELS = ["PowerEdge R740", "ProLiant DL380 Gen10", "ThinkSystem SR650"]
_SERVER_CPUS = [
    "Intel Xeon Silver 4210", "Intel Xeon Gold 5218",
    "Intel Xeon Silver 4314", "AMD EPYC 7313",
]
_SERVER_OS = [
    "Windows Server 2022", "Ubuntu Server 24.04",
    "Red Hat Enterprise Linux", "VMware ESXi",
]
_SERVER_RAM = [64, 128, 256]
_SERVER_STORAGE_TB = [4, 8, 12, 16, 24]

_LOCATIONS = ["MATH101", "ENG202", "LIB201", "SCI110", "IT205", "ADMIN100"]
_FIRST_NAMES = ["John", "Jane", "James", "Mary", "Robert", "Linda"]
_LAST_NAMES = ["Smith", "Wilson", "Brown", "Davis", "Miller", "Garcia"]

_SMALL_DEFAULT = 500
_BENCHMARK_DEFAULT = 5000


def _date_between(rng: random.Random, start_year: int, end_year: int) -> str:
    """Return a random ISO date between two years, inclusive."""
    start = date(start_year, 1, 1).toordinal()
    end = date(end_year, 12, 31).toordinal()
    return date.fromordinal(rng.randint(start, end)).isoformat()


def _make_computer_row(rng: random.Random, index: int) -> list[str]:
    manufacturer = rng.choice(_COMPUTER_MANUFACTURERS)
    model = f"{rng.choice(_COMPUTER_MODELS)} {rng.randint(700, 7090)}"
    serial = f"{manufacturer[:2].upper()}{index:07d}"
    return [
        f"PC{index:04d}",
        manufacturer,
        model,
        serial,
        rng.choice(_COMPUTER_CPUS),
        str(rng.choice(_COMPUTER_RAM)),
        str(rng.choice(_COMPUTER_STORAGE)),
        rng.choice(_COMPUTER_OS),
        rng.choice(_LOCATIONS),
        f"{rng.choice(_FIRST_NAMES)} {rng.choice(_LAST_NAMES)}",
        _date_between(rng, 2020, 2025),
    ]


def _make_printer_row(rng: random.Random, index: int) -> list[str]:
    manufacturer = rng.choice(_PRINTER_MANUFACTURERS)
    model = f"{rng.choice(_PRINTER_MODELS)} {rng.randint(100, 9999)}"
    serial = f"{manufacturer[:2].upper()}{index:07d}"
    return [
        f"PR{index:04d}",
        manufacturer,
        model,
        serial,
        f"10.10.{rng.randint(1, 10)}.{rng.randint(1, 254)}",
        rng.choice(_PRINTER_TYPES),
        rng.choice(_PRINTER_TONERS),
        rng.choice(_LOCATIONS),
        f"SW-{rng.randint(1, 12):02d}-{rng.randint(1, 24):02d}",
        str(rng.randint(500, 50000)),
    ]


def _make_server_row(rng: random.Random, index: int) -> list[str]:
    manufacturer = rng.choice(_SERVER_MANUFACTURERS)
    model = rng.choice(_SERVER_MODELS)
    serial = f"{manufacturer[:2].upper()}{index:07d}"
    return [
        f"SV{index:04d}",
        manufacturer,
        model,
        serial,
        rng.choice(_SERVER_CPUS),
        str(rng.choice(_SERVER_RAM)),
        str(rng.choice(_SERVER_STORAGE_TB)),
        rng.choice(_SERVER_OS),
        f"192.168.{rng.randint(1, 10)}.{rng.randint(1, 254)}",
        f"Rack-{rng.choice('ABC')}{rng.randint(1, 10)}",
        rng.choice(["Yes", "No"]),
        _date_between(rng, 2026, 2030),
    ]


_ROW_BUILDERS = {
    "computer": _make_computer_row,
    "printer": _make_printer_row,
    "server": _make_server_row,
}


def _write_csv(path: Path, header: list[str], rows: list[list[str]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    return path


def generate_tier(out_dir: Path, asset_type: str, count: int, seed: int) -> Path:
    """Write one asset-type CSV with ``count`` rows into ``out_dir``."""
    rng = random.Random(f"{seed}:{asset_type}")
    header = HEADERS[asset_type]
    builder = _ROW_BUILDERS[asset_type]
    rows = [builder(rng, index) for index in range(1, count + 1)]
    return _write_csv(out_dir / f"{asset_type.capitalize()}s.csv", header, rows)


def _benchmark_split(total: int) -> tuple[int, int, int]:
    """Split a benchmark total into computer/printer/server counts."""
    computers = round(total * 0.4)
    printers = round(total * 0.3)
    servers = total - computers - printers
    return computers, printers, servers


def generate_fixtures(out_dir: Path) -> list[Path]:
    """Write the twelve dirty and edge-case fixture files."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    computer_base = [
        "Dell", "OptiPlex 7090", "DL7090A123", "Intel i7-11700", "16", "512",
        "Windows 11", "MATH101", "John Smith", "2024-03-15",
    ]

    written.append(_write_csv(out_dir / "duplicate_id.csv", COMPUTER_HEADER, [
        ["DUP001"] + computer_base,
        ["DUP001", "HP", "EliteDesk 800", "HP800B456", "Intel i5-9500", "8",
         "256", "Windows 10", "ENG202", "Jane Doe", "2023-01-10"],
    ]))

    written.append(_write_csv(out_dir / "duplicate_content.csv", COMPUTER_HEADER, [
        ["PC9001"] + computer_base,
        ["PC9002"] + computer_base,
    ]))

    written.append(_write_csv(out_dir / "missing_required.csv", COMPUTER_HEADER, [
        [""] + computer_base,
    ]))

    written.append(_write_csv(out_dir / "bad_date.csv", COMPUTER_HEADER, [
        ["PC9101"] + computer_base[:9] + ["2024-13-40"],
    ]))

    written.append(_write_csv(out_dir / "bad_ip.csv", PRINTER_HEADER, [
        ["PR9201", "HP", "LaserJet M404", "HPM404001", "999.1.1.1", "Laser",
         "148A", "LIB201", "SW-01-12", "3200"],
    ]))

    written.append(_write_csv(out_dir / "unknown_type.csv", ["FieldA", "FieldB"], [
        ["alpha", "beta"],
    ]))

    server_header_with_type = ["Type"] + SERVER_HEADER
    written.append(_write_csv(out_dir / "mixed_type_casing.csv", server_header_with_type, [
        ["SRV", "SV9301", "Dell", "PowerEdge R740", "DLR740001",
         "Intel Xeon Silver 4210", "64", "4", "Windows Server 2022",
         "192.168.1.10", "Rack-A1", "Yes", "2028-05-31"],
        ["Servers", "SV9302", "HPE", "ProLiant DL380 Gen10", "HPE380002",
         "Intel Xeon Gold 5218", "128", "8", "VMware ESXi", "192.168.1.11",
         "Rack-A2", "Yes", "2027-11-15"],
    ]))

    empty_path = out_dir / "empty.csv"
    empty_path.write_text("", encoding="utf-8")
    written.append(empty_path)

    written.append(_write_csv(out_dir / "header_only.csv", COMPUTER_HEADER, []))

    unexpected_header = [
        "AssetTag", "Manufacturer", "Model", "SerialNumber", "CPU", "RAM_GB",
        "Storage_GB", "OperatingSystem", "AssignedTo", "PurchaseDate", "Notes",
    ]
    written.append(_write_csv(out_dir / "unexpected_columns.csv", unexpected_header, [
        ["PC9401", "Dell", "OptiPlex 7090", "DL7090A123", "Intel i7-11700",
         "16", "512", "Windows 11", "John Smith", "2024-03-15", "extra note"],
    ]))

    written.append(_write_csv(out_dir / "extra_cells.csv", PRINTER_HEADER, [
        ["PR9501", "HP", "LaserJet M404", "HPM404001", "10.10.1.15", "Laser",
         "148A", "LIB201", "SW-01-12", "3200", "extra"],
    ]))

    written.append(_write_csv(out_dir / "all_problems.csv", COMPUTER_HEADER, [
        ["DUP001"] + computer_base,
        ["DUP001", "HP", "EliteDesk 800", "HP800B456", "Intel i5-9500", "8",
         "256", "Windows 10", "ENG202", "Jane Doe", "2023-01-10"],
        [""] + computer_base,
        ["PC9101"] + computer_base[:9] + ["2024-13-40"],
        ["PC9601", "Lenovo", "ThinkCentre M720", "LN720C567", "Intel i5-9500",
         "16", "512", "Windows 10", "LIB201", "James Wilson", "2021-11-30"],
    ]))

    lab_machines_header = [
        "AssetTag", "Manufacturer", "Model", "SerialNumber", "CPU", "RAM_GB",
        "OperatingSystem", "Location", "AssignedTo", "PurchaseDate",
    ]
    written.append(_write_csv(out_dir / "lab_machines.csv", lab_machines_header, [
        ["LM1001", "Dell", "OptiPlex 7090", "DL7090A123", "Intel i7-11700",
         "16", "Windows 11", "MATH101", "John Smith", "2024-03-15"],
        ["LM1002", "HP", "EliteDesk 800", "HP800B456", "Intel i5-9500",
         "8", "Windows 10", "ENG202", "Jane Doe", "2023-01-10"],
    ]))

    return written


def run(
    preset: str,
    count: int | None,
    asset_type: str | None,
    out: str,
    seed: int,
) -> list[Path]:
    """Generate the requested tiers and return every written path."""
    out_root = Path(out)
    written: list[Path] = []

    def small() -> None:
        types = [asset_type] if asset_type else list(HEADERS)
        per_type = count if count else _SMALL_DEFAULT
        for asset_kind in types:
            written.append(
                generate_tier(out_root / "small", asset_kind, per_type, seed)
            )

    def benchmark() -> None:
        computers, printers, servers = _benchmark_split(count if count else _BENCHMARK_DEFAULT)
        splits = {"computer": computers, "printer": printers, "server": servers}
        types = [asset_type] if asset_type else list(HEADERS)
        for asset_kind in types:
            written.append(
                generate_tier(out_root / "benchmark", asset_kind, splits[asset_kind], seed)
            )

    def fixtures() -> None:
        written.extend(generate_fixtures(out_root / "fixtures"))

    if preset in ("small", "all"):
        small()
    if preset in ("benchmark", "all"):
        benchmark()
    if preset in ("fixtures", "all"):
        fixtures()

    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate AssetVault test CSVs.")
    parser.add_argument("--preset", choices=["all", "small", "benchmark", "fixtures"],
                        default="small", help="which tier to generate")
    parser.add_argument("--count", type=int, default=None,
                        help="override the row count")
    parser.add_argument("--type", choices=list(HEADERS), default=None,
                        help="only generate one asset type")
    parser.add_argument("--out", default="data/generated",
                        help="output root directory")
    parser.add_argument("--seed", type=int, default=244,
                        help="random seed for deterministic output")
    args = parser.parse_args(argv)

    written = run(args.preset, args.count, args.type, args.out, args.seed)
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
