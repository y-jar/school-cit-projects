# asset_core.py - AssetVault (CIT 244 wk13)
# version: 0.8

"""Shared schema, normalization, validation, provenance, and collision rules.

Author: Jones Park.

This module is the single source of truth for the AssetVault unified asset
schema. It defines the base fields, the per-type detail fields, the value
normalization helpers, the row builder, the record validator, the duplicate
content fingerprint, the import report, and the first-wins merge logic. The
converter, the GUI, and the benchmark app import these rules and never fork
them.

It never imports tkinter and never writes files.

Usage:
    from asset_core import build_record, validate_record, merge_records

    record, errors = build_record(source_row, "computer", "Computers.csv",
                                  2, "2026-11-23T19:04:00Z")
    problems = validate_record(record)
"""

import ipaddress
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime

# BUILD ROLE: these constants are the schema contract. Every module that
# needs a field name or a canonical type imports it from here.
# DELIVER ROLE: section 4 of the psd is implemented by these constants.

BASE_FIELDS: tuple[str, ...] = (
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

DETAILS_KEY = "details"

PROVENANCE_FIELDS: tuple[str, ...] = (
    "source_file",
    "source_line",
    "imported_at",
)

# Every key a built record carries: base fields, the details map, provenance.
RECORD_KEYS: tuple[str, ...] = BASE_FIELDS + (DETAILS_KEY,) + PROVENANCE_FIELDS

ASSET_TYPES: tuple[str, ...] = ("computer", "printer", "server")

STATUS_VALUES: tuple[str, ...] = ("active", "in-stock", "maintenance", "retired")

TYPE_DETAIL_FIELDS: dict[str, tuple[str, ...]] = {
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

CANONICAL_STATUS: dict[str, str] = {
    "active": "active",
    "in use": "active",
    "in-use": "active",
    "deployed": "active",
    "in stock": "in-stock",
    "in-stock": "in-stock",
    "spare": "in-stock",
    "maintenance": "maintenance",
    "repair": "maintenance",
    "retired": "retired",
    "disposed": "retired",
}

_ASSET_TYPE_MAP: dict[str, str] = {
    "computer": "computer",
    "computers": "computer",
    "pc": "computer",
    "pcs": "computer",
    "workstation": "computer",
    "workstations": "computer",
    "desktop": "computer",
    "desktops": "computer",
    "laptop": "computer",
    "laptops": "computer",
    "printer": "printer",
    "printers": "printer",
    "server": "server",
    "servers": "server",
    "srv": "server",
    "srvr": "server",
}

_INTEGER_RE = re.compile(r"^-?\d+$")

_BOOL_TRUE = {"yes", "true", "1", "y"}
_BOOL_FALSE = {"no", "false", "0", "n"}

_DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y")

# Error codes that map one-to-one onto ImportReport field counts. Codes may
# carry a ":field" suffix for traceability in rejected_rows.csv.
_ERROR_FIELDS: dict[str, str] = {
    "invalid_date": "invalid_date",
    "invalid_ip": "invalid_ip",
    "invalid_number": "invalid_number",
    "invalid_boolean": "invalid_boolean",
    "missing_detail_key": "missing_detail_key",
    "unexpected_field": "unexpected_field",
    "missing_required": "missing_required",
    "unknown_asset_type": "unknown_asset_type",
}


def _cell(source_row: dict, *names: str):
    """Return the first non-missing value for any of the given column names.

    Matching is case-insensitive and ignores surrounding whitespace, so both
    the legacy headers (``AssetTag``) and lowercase aliases resolve.
    """
    lowered = {str(key).strip().lower(): value for key, value in source_row.items()}
    for name in names:
        key = name.strip().lower()
        if key in lowered:
            return lowered[key]
    return None


def normalize_asset_type(value) -> str | None:
    """Map casing, plural, and coded forms to a canonical asset type."""
    if value is None:
        return None
    text = " ".join(str(value).strip().lower().split())
    return _ASSET_TYPE_MAP.get(text)


def normalize_text(value) -> str | None:
    """Trim, collapse internal whitespace, and turn empty into null."""
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def normalize_asset_id(value) -> str | None:
    """Trim an asset tag. Empty becomes null. Case is preserved here."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def normalize_status(value) -> str:
    """Map a status word to the canonical vocabulary, defaulting to active."""
    if value is None:
        return "active"
    text = str(value).strip().lower()
    return CANONICAL_STATUS.get(text, "active")


def normalize_role(value) -> str | None:
    """Map a virtualization flag to a canonical server role."""
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in ("yes", "true", "1"):
        return "virtualization_host"
    if text in ("no", "false", "0"):
        return "standalone"
    return None


def parse_date(value, field_name: str, errors: list[str]) -> str | None:
    """Normalize a date to ISO YYYY-MM-DD or null, recording invalid_date."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    for date_format in _DATE_FORMATS:
        try:
            parsed = datetime.strptime(text, date_format)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    errors.append(f"invalid_date:{field_name}")
    return None


def parse_ip(value, field_name: str, errors: list[str]) -> str | None:
    """Validate an IPv4 address and return its canonical form, or null."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    try:
        return str(ipaddress.IPv4Address(text))
    except (ipaddress.AddressValueError, ValueError):
        errors.append(f"invalid_ip:{field_name}")
        return None


def parse_int(value, field_name: str, errors: list[str]) -> int | None:
    """Parse a plain non-negative integer string, or null on a bad value."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    if not _INTEGER_RE.match(text):
        errors.append(f"invalid_number:{field_name}")
        return None
    number = int(text)
    if number < 0:
        errors.append(f"invalid_number:{field_name}")
        return None
    return number


def parse_bool(value, field_name: str, errors: list[str]) -> bool | None:
    """Parse a boolean word or digit, or null on a bad value."""
    if value is None:
        return None
    text = str(value).strip().lower()
    if text == "":
        return None
    if text in _BOOL_TRUE:
        return True
    if text in _BOOL_FALSE:
        return False
    errors.append(f"invalid_boolean:{field_name}")
    return None


def storage_tb_to_gb(value, errors: list[str]) -> int | None:
    """Convert a terabyte value to whole gigabytes (multiply by 1024)."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    try:
        terabytes = float(text)
    except ValueError:
        errors.append("invalid_number:storage_gb")
        return None
    if terabytes < 0:
        errors.append("invalid_number:storage_gb")
        return None
    return round(terabytes * 1024)


def _is_iso_date(value) -> bool:
    """Return True when the value is a strict ISO YYYY-MM-DD string."""
    try:
        datetime.strptime(str(value), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _derived_is_color(printer_type, model) -> bool:
    """Return True when the printer type or model mentions color."""
    haystack = " ".join(part for part in (printer_type, model) if part).lower()
    return "color" in haystack


def derive_is_color(printer_type, model) -> bool:
    """Public wrapper so the GUI derives printer color from one place."""
    return _derived_is_color(printer_type, model)


def derive_is_networked(network_port) -> bool:
    """Return True when the printer has a non-empty network port."""
    return bool(network_port)


def derive_hostname(manufacturer, model, asset_id) -> str | None:
    """Return the display name from manufacturer, model, then asset_id."""
    if manufacturer and model:
        return f"{manufacturer} {model}"
    if model:
        return model
    return asset_id


def build_record(
    source_row: dict,
    asset_type: str,
    source_file: str,
    source_line: int,
    imported_at: str,
    counters: dict | None = None,
) -> tuple[dict, list[str]]:
    """Map one legacy CSV row to a unified record plus a list of errors.

    ``asset_type`` must already be canonical. ``counters``, when given, is a
    mutable dict that accumulates non-error conversion facts: ``slash_dates``
    and ``storage_converted``.
    """
    errors: list[str] = []
    if counters is None:
        counters = {}

    asset_id = normalize_asset_id(_cell(source_row, "AssetTag", "asset_id"))
    manufacturer = normalize_text(_cell(source_row, "Manufacturer", "manufacturer"))
    model = normalize_text(_cell(source_row, "Model", "model"))
    serial_number = normalize_text(_cell(source_row, "SerialNumber", "serial_number"))

    if manufacturer and model:
        hostname_or_name = f"{manufacturer} {model}"
    elif model:
        hostname_or_name = model
    else:
        hostname_or_name = asset_id

    department = normalize_text(_cell(source_row, "Department", "department"))
    location = normalize_text(_cell(source_row, "Location", "location"))
    status = normalize_status(_cell(source_row, "Status", "status"))
    assigned_to = normalize_text(_cell(source_row, "AssignedTo", "assigned_to"))

    purchase_date = parse_date(
        _cell(source_row, "PurchaseDate", "purchase_date"), "purchase_date", errors
    )
    warranty_end = parse_date(
        _cell(source_row, "WarrantyExpiration", "warranty_end"), "warranty_end", errors
    )

    for field_name, column, parsed in (
        ("purchase_date", "PurchaseDate", purchase_date),
        ("warranty_end", "WarrantyExpiration", warranty_end),
    ):
        raw = _cell(source_row, column, field_name)
        if raw is not None and "/" in str(raw) and parsed is not None:
            counters["slash_dates"] = counters.get("slash_dates", 0) + 1

    details = _build_details(source_row, asset_type, model, errors, counters)

    record = {
        "asset_id": asset_id,
        "asset_type": asset_type,
        "hostname_or_name": hostname_or_name,
        "manufacturer": manufacturer,
        "model": model,
        "serial_number": serial_number,
        "department": department,
        "location": location,
        "status": status,
        "purchase_date": purchase_date,
        "warranty_end": warranty_end,
        "assigned_to": assigned_to,
        "details": details,
        "source_file": source_file,
        "source_line": source_line,
        "imported_at": imported_at,
    }
    return record, errors


def _build_details(source_row, asset_type, model, errors, counters) -> dict:
    """Build the type-specific details dictionary for one record."""
    if asset_type == "computer":
        return {
            "os": normalize_text(_cell(source_row, "OperatingSystem", "os")),
            "cpu": normalize_text(_cell(source_row, "CPU", "cpu")),
            "ram_gb": parse_int(_cell(source_row, "RAM_GB", "ram_gb"), "ram_gb", errors),
            "storage_gb": parse_int(
                _cell(source_row, "Storage_GB", "storage_gb"), "storage_gb", errors
            ),
        }

    if asset_type == "printer":
        printer_type = normalize_text(_cell(source_row, "PrinterType", "printer_type"))
        network_port = normalize_text(_cell(source_row, "NetworkPort", "network_port"))
        return {
            "ip_address": parse_ip(
                _cell(source_row, "IPAddress", "ip_address"), "ip_address", errors
            ),
            "printer_type": printer_type,
            "toner_model": normalize_text(_cell(source_row, "TonerModel", "toner_model")),
            "network_port": network_port,
            "is_color": derive_is_color(printer_type, model),
            "is_networked": derive_is_networked(network_port),
            "page_count": parse_int(
                _cell(source_row, "MonthlyPageCount", "page_count"), "page_count", errors
            ),
        }

    if asset_type == "server":
        storage_tb = _cell(source_row, "Storage_TB", "storage_tb")
        if storage_tb is not None and str(storage_tb).strip() != "":
            storage_gb = storage_tb_to_gb(storage_tb, errors)
            if storage_gb is not None:
                counters["storage_converted"] = counters.get("storage_converted", 0) + 1
        else:
            storage_gb = parse_int(
                _cell(source_row, "Storage_GB", "storage_gb"), "storage_gb", errors
            )
        return {
            "ip_address": parse_ip(
                _cell(source_row, "IPAddress", "ip_address"), "ip_address", errors
            ),
            "os": normalize_text(_cell(source_row, "OperatingSystem", "os")),
            "cpu": normalize_text(_cell(source_row, "CPU", "cpu")),
            "cpu_cores": parse_int(
                _cell(source_row, "CPUCores", "CPU_Cores", "cpu_cores"),
                "cpu_cores",
                errors,
            ),
            "ram_gb": parse_int(_cell(source_row, "RAM_GB", "ram_gb"), "ram_gb", errors),
            "storage_gb": storage_gb,
            "rack_unit": normalize_text(_cell(source_row, "Rack", "rack_unit")),
            "role": normalize_role(_cell(source_row, "VirtualizationHost", "role")),
        }

    return {}


def validate_record(record: dict) -> list[str]:
    """Return the structural problems in a record, without mutating it."""
    errors: list[str] = []

    asset_id = record.get("asset_id")
    if not asset_id or not str(asset_id).strip():
        errors.append("missing_required")

    asset_type = record.get("asset_type")
    if asset_type not in ASSET_TYPES:
        errors.append("unknown_asset_type")

    for date_field in ("purchase_date", "warranty_end"):
        value = record.get(date_field)
        if value is not None and not _is_iso_date(value):
            errors.append(f"invalid_date:{date_field}")

    details = record.get("details")
    if not isinstance(details, dict):
        errors.append("missing_detail_key:details")
    else:
        if asset_type in TYPE_DETAIL_FIELDS:
            expected = TYPE_DETAIL_FIELDS[asset_type]
            for key in expected:
                if key not in details:
                    errors.append(f"missing_detail_key:{key}")
            for key in details:
                if key not in expected:
                    errors.append(f"unexpected_field:{key}")
            ip_value = details.get("ip_address")
            if ip_value is not None:
                try:
                    ipaddress.IPv4Address(str(ip_value))
                except (ipaddress.AddressValueError, ValueError):
                    errors.append("invalid_ip:ip_address")
            for number_field in ("ram_gb", "storage_gb", "page_count", "cpu_cores"):
                number_value = details.get(number_field)
                if number_value is not None and (
                    not isinstance(number_value, int)
                    or isinstance(number_value, bool)
                    or number_value < 0
                ):
                    errors.append(f"invalid_number:{number_field}")
            for bool_field in ("is_color", "is_networked"):
                bool_value = details.get(bool_field)
                if bool_value is not None and not isinstance(bool_value, bool):
                    errors.append(f"invalid_boolean:{bool_field}")

    known_keys = set(RECORD_KEYS)
    for key in record:
        if key not in known_keys:
            errors.append(f"unexpected_field:{key}")

    return errors


def record_fingerprint(record: dict) -> str:
    """Return a canonical string of a record's content.

    Provenance and ``asset_id`` are excluded so two rows that describe the
    same asset under different tags still compare as duplicates.
    """
    content = {
        key: value
        for key, value in record.items()
        if key not in ("asset_id", "source_file", "source_line", "imported_at")
    }
    return json.dumps(content, sort_keys=True, default=str)


@dataclass
class ImportReport:
    """Counts gathered during one conversion run.

    Field error codes map onto these fields through ``record_errors``.
    """

    files_read: int = 0
    rows_read: int = 0
    valid: int = 0
    skipped_blank: int = 0
    quarantined: int = 0
    duplicate_asset_id: int = 0
    duplicate_record: int = 0
    missing_required: int = 0
    unknown_asset_type: int = 0
    invalid_date: int = 0
    invalid_ip: int = 0
    invalid_number: int = 0
    invalid_boolean: int = 0
    missing_detail_key: int = 0
    unexpected_field: int = 0
    slash_dates: int = 0
    extra_cells: int = 0
    storage_converted: int = 0
    category_detected: int = 0

    def record_error(self, code: str) -> None:
        """Increment the matching count for one error code."""
        base = code.split(":", 1)[0]
        field_name = _ERROR_FIELDS.get(base)
        if field_name is not None:
            setattr(self, field_name, getattr(self, field_name) + 1)

    def record_errors(self, errors: list[str]) -> None:
        """Increment counts for a whole list of error codes."""
        for code in errors:
            self.record_error(code)

    def add(self, other: "ImportReport") -> None:
        """Fold another report's counts into this one."""
        for key in asdict(self):
            setattr(self, key, getattr(self, key) + getattr(other, key))

    def counts(self) -> dict[str, int]:
        """Return the report as a plain dict."""
        return asdict(self)

    def summary(self) -> str:
        """Return a human-readable, multi-line report."""
        lines = [
            f"files read: {self.files_read}",
            f"rows read: {self.rows_read}",
            f"valid: {self.valid}",
            f"skipped blank: {self.skipped_blank}",
            f"quarantined: {self.quarantined}",
            f"duplicate asset_id: {self.duplicate_asset_id}",
            f"duplicate record: {self.duplicate_record}",
            f"missing required: {self.missing_required}",
            f"unknown asset type: {self.unknown_asset_type}",
            f"invalid date: {self.invalid_date}",
            f"invalid ip: {self.invalid_ip}",
            f"invalid number: {self.invalid_number}",
            f"invalid boolean: {self.invalid_boolean}",
            f"missing detail key: {self.missing_detail_key}",
            f"unexpected field: {self.unexpected_field}",
            f"slash dates: {self.slash_dates}",
            f"extra cells: {self.extra_cells}",
            f"storage converted: {self.storage_converted}",
            f"category detected: {self.category_detected}",
        ]
        return "\n".join(lines)


def merge_records(
    existing: dict,
    new_records: list[tuple[dict, list[str]]],
    quarantine: list | None = None,
) -> tuple[list[dict], ImportReport]:
    """Apply the first-wins rule and return accepted records plus a report.

    ``existing`` maps ``casefold(asset_id)`` to an accepted record and is
    mutated in place. ``new_records`` is a list of ``(record, errors)``
    pairs. ``quarantine``, when given, receives ``(record, errors, reason)``
    triples for every rejected row so the caller can write them out. The
    caller owns ``rows_read`` because blank and unknown-type rows are
    handled before merge.
    """
    report = ImportReport()
    accepted: list[dict] = []
    fingerprints: set[str] = set()

    for record in existing.values():
        fingerprints.add(record_fingerprint(record))

    for record, errors in new_records:
        report.record_errors(errors)

        asset_id = record.get("asset_id")
        if not asset_id or not str(asset_id).strip():
            report.missing_required += 1
            report.quarantined += 1
            if quarantine is not None:
                quarantine.append((record, errors, "missing_required"))
            continue

        key = str(asset_id).casefold()
        if key in existing:
            report.duplicate_asset_id += 1
            report.quarantined += 1
            if quarantine is not None:
                quarantine.append((record, errors, "duplicate_asset_id"))
            continue

        fingerprint = record_fingerprint(record)
        if fingerprint in fingerprints:
            report.duplicate_record += 1
            report.quarantined += 1
            if quarantine is not None:
                quarantine.append((record, errors, "duplicate_record"))
            continue

        existing[key] = record
        fingerprints.add(fingerprint)
        accepted.append(record)
        report.valid += 1

    return accepted, report
