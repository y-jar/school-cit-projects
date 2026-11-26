# convert_app.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Data conversion utility: legacy CSVs to a portable JSON inventory.

Author: Jones Park.

This module reads one or more legacy asset CSVs, detects each file's asset
type from the file name then the column signature, builds and validates
records through ``asset_core``, applies the first-wins collision rule, and
writes ``inventory.json`` plus a ``rejected_rows.csv`` quarantine report.

It never writes into ``provided.info/``.

Usage:
    python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
"""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

from asset_core import ImportReport, build_record, merge_records, normalize_asset_type
from inventory_store import Inventory, save_inventory

# BUILD ROLE: the converter is the only application that turns rows into the
# inventory. It imports every schema rule from asset_core.
# DELIVER ROLE: section 5 of the psd is implemented here.

_NAME_KEYWORDS = {
    "computer": ("computer", "pc", "workstation"),
    "server": ("server", "srv"),
    "printer": ("printer", "print"),
}

# Expected legacy columns per type, lowercased, for signature scoring. A
# near-miss file (a misspelled name or a missing column) still scores high
# enough to be recognized.
TYPE_EXPECTED_COLUMNS = {
    "computer": {
        "assettag", "manufacturer", "model", "serialnumber", "cpu", "ram_gb",
        "storage_gb", "operatingsystem", "location", "assignedto", "purchasedate",
    },
    "printer": {
        "assettag", "manufacturer", "model", "serialnumber", "ipaddress",
        "printertype", "tonermodel", "location", "networkport", "monthlypagecount",
    },
    "server": {
        "assettag", "manufacturer", "model", "serialnumber", "cpu", "ram_gb",
        "storage_tb", "operatingsystem", "ipaddress", "rack", "virtualizationhost",
        "warrantyexpiration",
    },
}

_SIGNATURE_THRESHOLD = 0.5


def detect_type_from_name(filename: str) -> str | None:
    """Detect an asset type from a file name, or None when it matches none."""
    name = Path(filename).name.lower()
    for asset_type, keywords in _NAME_KEYWORDS.items():
        if any(keyword in name for keyword in keywords):
            return asset_type
    return None


def detect_type_from_signature(header: list[str]) -> str | None:
    """Detect an asset type from a column signature, or None.

    Scores each type by the fraction of its expected columns that are
    present, then returns the unique best type when it meets the threshold
    and beats every other type. This recognizes near-miss files (a misspelled
    name, or one missing column) that the old exact rules would reject.
    """
    columns = {column.strip().lower() for column in header}
    scores = {
        asset_type: len(TYPE_EXPECTED_COLUMNS[asset_type] & columns)
        / len(TYPE_EXPECTED_COLUMNS[asset_type])
        for asset_type in TYPE_EXPECTED_COLUMNS
    }
    best_type, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score < _SIGNATURE_THRESHOLD:
        return None
    if list(scores.values()).count(best_score) > 1:
        return None
    return best_type


def _read_header(path: str) -> list[str] | None:
    """Return the header row of a CSV, or None when the file has no rows."""
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        try:
            return [str(column).strip() for column in next(reader)]
        except StopIteration:
            return None


def detect_file_type(filename: str, header: list[str] | None) -> str | None:
    """Return the detected type for one file, name first then signature."""
    by_name = detect_type_from_name(filename)
    if by_name is not None:
        return by_name
    if header is not None:
        return detect_type_from_signature(header)
    return None


def detect_file_types(paths: list[str]) -> dict[str, str | None]:
    """Map each path to its detected type, or None when undetectable."""
    result = {}
    for path in paths:
        result[Path(path).name] = detect_file_type(Path(path).name, _read_header(path))
    return result


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _counts_by_type(inventory: Inventory) -> dict:
    counts = {"computer": 0, "printer": 0, "server": 0}
    for record in inventory.assets.values():
        asset_type = record.get("asset_type")
        if asset_type in counts:
            counts[asset_type] += 1
    return counts


def _write_rejected(
    rejected_entries: list,
    column_order: list[str],
    rejected_path: Path,
) -> None:
    """Write the quarantine report, preserving original source columns."""
    header = column_order + ["_errors", "_source_file", "_source_line"]
    with open(rejected_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        for source, codes, _reason, source_file, source_line in rejected_entries:
            row = [source.get(column, "") for column in column_order]
            row.append(";".join(codes))
            row.append(source_file)
            row.append(source_line)
            writer.writerow(row)


def _convert(
    paths: list[str],
    imported_at: str,
    type_overrides: dict | None = None,
) -> tuple[Inventory, ImportReport, list, list[str]]:
    """Build an inventory and report from ``paths`` without writing files."""
    report = ImportReport()
    report.files_read = len(paths)
    type_overrides = type_overrides or {}

    existing: dict = {}
    pending: list[tuple[dict, dict, list[str]]] = []
    direct_rejected: list = []
    merge_quarantine: list = []
    column_order: list[str] = []
    import_order: list[str] = []
    counters: dict = {}
    detected_types: dict[str, str] = {}

    for path in paths:
        filename = Path(path).name
        import_order.append(filename)

        with open(path, newline="", encoding="utf-8") as handle:
            reader = csv.reader(handle)
            try:
                header = next(reader)
            except StopIteration:
                continue
            header = [str(column).strip() for column in header]
            for column in header:
                if column not in column_order:
                    column_order.append(column)

            file_type = detect_file_type(filename, header)
            if file_type is not None and detect_type_from_name(filename) is None:
                detected_types[filename] = file_type
            if filename in type_overrides:
                file_type = type_overrides[filename]

            for line_number, row in enumerate(reader, start=2):
                report.rows_read += 1
                if len(row) > len(header):
                    report.extra_cells += 1
                    row = row[: len(header)]
                row = list(row) + [""] * (len(header) - len(row))
                if all(str(cell).strip() == "" for cell in row):
                    report.skipped_blank += 1
                    continue

                source = dict(zip(header, row))

                if file_type is None:
                    report.unknown_asset_type += 1
                    report.quarantined += 1
                    direct_rejected.append(
                        (source, [], "unknown_asset_type", filename, line_number)
                    )
                    continue

                row_type = file_type
                type_cell = source.get("Type", source.get("AssetType"))
                if type_cell is not None and str(type_cell).strip() != "":
                    row_type = normalize_asset_type(type_cell)
                    if row_type is None:
                        report.unknown_asset_type += 1
                        report.quarantined += 1
                        direct_rejected.append(
                            (source, [], "unknown_asset_type", filename, line_number)
                        )
                        continue

                record, errors = build_record(
                    source, row_type, filename, line_number, imported_at, counters
                )
                pending.append((source, record, errors))

    source_by_record = {id(record): source for source, record, _errors in pending}
    accepted, merge_report = merge_records(
        existing, [(record, errors) for _source, record, errors in pending], merge_quarantine
    )
    report.add(merge_report)
    report.slash_dates = counters.get("slash_dates", 0)
    report.storage_converted = counters.get("storage_converted", 0)
    report.category_detected = len(detected_types)

    inventory = Inventory()
    for record in accepted:
        inventory.add_record(record)
    inventory.meta = {
        "source_files": [Path(path).name for path in paths],
        "import_order": import_order,
        "counts_by_type": _counts_by_type(inventory),
        "detected_types": detected_types,
    }

    rejected_entries: list = []
    for source, errors, reason, source_file, source_line in direct_rejected:
        rejected_entries.append((source, [reason] + errors, reason, source_file, source_line))
    for record, errors, reason in merge_quarantine:
        source = source_by_record.get(id(record), {})
        rejected_entries.append(
            (source, [reason] + errors, reason, record.get("source_file"), record.get("source_line"))
        )

    return inventory, report, rejected_entries, column_order


def convert_in_memory(paths: list[str], imported_at: str | None = None, type_overrides: dict | None = None):
    """Convert CSVs into an inventory and report without writing files."""
    if imported_at is None:
        imported_at = _utc_now()
    inventory, report, rejected_entries, _column_order = _convert(paths, imported_at, type_overrides)
    return inventory, report, rejected_entries


def convert_paths(
    paths: list[str],
    out_path: str | Path,
    imported_at: str | None = None,
    type_overrides: dict | None = None,
) -> tuple[Inventory, ImportReport, list]:
    """Convert every CSV in ``paths`` into one inventory and a report.

    Returns ``(inventory, report, rejected_entries)``. Writes
    ``out_path`` (inventory JSON) and ``rejected_rows.csv`` beside it.
    """
    if imported_at is None:
        imported_at = _utc_now()

    inventory, report, rejected_entries, column_order = _convert(paths, imported_at, type_overrides)

    save_inventory(inventory, Path(out_path))
    _write_rejected(rejected_entries, column_order, Path(out_path).parent / "rejected_rows.csv")

    return inventory, report, rejected_entries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert legacy asset CSVs into a JSON inventory."
    )
    parser.add_argument("paths", nargs="+", help="one or more CSV files to convert")
    parser.add_argument("--out", default="data/inventory.json",
                        help="output inventory JSON path")
    args = parser.parse_args(argv)

    inventory, report, _rejected = convert_paths(args.paths, args.out)
    print("Import order:", ", ".join(inventory.meta.get("import_order", [])))
    print(report.summary())
    print(f"inventory written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
