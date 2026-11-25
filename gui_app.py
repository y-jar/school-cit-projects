# gui_app.py - AssetVault (CIT 244 wk13)
# version: 0.5

"""Tkinter inventory management GUI for AssetVault.

Author: Jones Park.

This module is the view and controller for the inventory. It loads,
searches, filters, adds, edits, deletes, and saves records, and shows
statistics. It imports every schema and validation rule from
``asset_core`` and every persistence call from ``inventory_store`` and
``convert_app``; it never redeclares the schema.

Usage:
    import gui_app
    gui_app.main()
"""

import tkinter as tk
from datetime import date, datetime, timezone
from tkinter import filedialog, messagebox, ttk

from asset_core import (
    ASSET_TYPES,
    STATUS_VALUES,
    TYPE_DETAIL_FIELDS,
    derive_hostname,
    derive_is_color,
    derive_is_networked,
    normalize_asset_id,
    normalize_status,
    normalize_text,
    parse_date,
    parse_int,
    parse_ip,
    validate_record,
)
from convert_app import convert_in_memory
from inventory_store import Inventory, InventoryError, load_inventory, save_inventory

# BUILD ROLE: the GUI is the only human-facing app. It calls the domain and
# persistence modules and never forks their rules.
# DELIVER ROLE: section 8 of the psd is implemented here.

TABLE_COLUMNS = (
    "asset_id", "asset_type", "hostname_or_name", "department", "location",
    "status", "purchase_date", "warranty_end", "assigned_to", "details_summary",
)

_TYPE_DISPLAY = {"Computer": "computer", "Printer": "printer", "Server": "server"}
_TYPE_DISPLAY_TO_CANON = _TYPE_DISPLAY
_TYPE_CANON_TO_DISPLAY = {value: key for key, value in _TYPE_DISPLAY.items()}

_ROLE_DISPLAY = {"Virtualization Host": "virtualization_host", "Standalone": "standalone"}
_ROLE_CANON_TO_DISPLAY = {value: key for key, value in _ROLE_DISPLAY.items()}

_BASE_EDIT_FIELDS = [
    ("Asset ID", "asset_id", "text"),
    ("Type", "asset_type", "type_combo"),
    ("Manufacturer", "manufacturer", "text"),
    ("Model", "model", "text"),
    ("Serial Number", "serial_number", "text"),
    ("Department", "department", "text"),
    ("Location", "location", "text"),
    ("Status", "status", "status_combo"),
    ("Purchase Date", "purchase_date", "date"),
    ("Warranty End", "warranty_end", "date"),
    ("Assigned To", "assigned_to", "text"),
]

_DETAIL_EDIT_FIELDS = {
    "computer": [
        ("Operating System", "os", "text"),
        ("CPU", "cpu", "text"),
        ("RAM (GB)", "ram_gb", "int"),
        ("Storage (GB)", "storage_gb", "int"),
    ],
    "printer": [
        ("IP Address", "ip_address", "ip"),
        ("Printer Type", "printer_type", "text"),
        ("Toner Model", "toner_model", "text"),
        ("Network Port", "network_port", "text"),
        ("Page Count", "page_count", "int"),
    ],
    "server": [
        ("IP Address", "ip_address", "ip"),
        ("Operating System", "os", "text"),
        ("CPU", "cpu", "text"),
        ("CPU Cores", "cpu_cores", "int"),
        ("RAM (GB)", "ram_gb", "int"),
        ("Storage (GB)", "storage_gb", "int"),
        ("Rack Unit", "rack_unit", "text"),
        ("Role", "role", "role_combo"),
    ],
}


def details_summary(record: dict) -> str:
    """Return a short, type-aware summary of a record's details."""
    details = record.get("details") or {}
    asset_type = record.get("asset_type")
    parts: list[str] = []

    if asset_type == "computer":
        for value in (details.get("os"), details.get("cpu")):
            if value:
                parts.append(str(value))
        for label, key in (("RAM", "ram_gb"), ("storage", "storage_gb")):
            if details.get(key) is not None:
                parts.append(f"{details[key]} GB {label}")
    elif asset_type == "printer":
        for value in (details.get("printer_type"), details.get("ip_address"),
                      details.get("toner_model")):
            if value:
                parts.append(str(value))
        if details.get("page_count") is not None:
            parts.append(f"{details['page_count']} pages/mo")
    elif asset_type == "server":
        for value in (details.get("os"), details.get("cpu")):
            if value:
                parts.append(str(value))
        for label, key in (("RAM", "ram_gb"), ("storage", "storage_gb")):
            if details.get(key) is not None:
                parts.append(f"{details[key]} GB {label}")

    return ", ".join(parts)


class AssetForm:
    """A modal add/edit form that returns a validated record or None."""

    def __init__(self, parent, record: dict | None = None):
        self.parent = parent
        self.record = record
        self.result: dict | None = None
        self.entries: dict[str, dict] = {}
        self.detail_entries: dict[str, dict] = {}

        self.window = tk.Toplevel(parent)
        self.window.title("Add Asset" if record is None else "Edit Asset")
        self.window.transient(parent)
        self.window.grab_set()
        self._build()

    def _make_widget(self, parent, kind: str, values: tuple | None = None):
        variable = tk.StringVar()
        if kind == "type_combo":
            widget = ttk.Combobox(parent, textvariable=variable,
                                  values=list(_TYPE_DISPLAY), state="readonly")
        elif kind == "status_combo":
            widget = ttk.Combobox(parent, textvariable=variable,
                                  values=list(STATUS_VALUES), state="readonly")
        elif kind == "role_combo":
            widget = ttk.Combobox(parent, textvariable=variable,
                                  values=list(_ROLE_DISPLAY) + [""], state="readonly")
        else:
            widget = ttk.Entry(parent, textvariable=variable)
        return variable, widget

    def _build(self):
        container = ttk.Frame(self.window, padding=10)
        container.pack(fill="both", expand=True)

        base_frame = ttk.LabelFrame(container, text="Base fields", padding=6)
        base_frame.pack(fill="x", padx=2, pady=2)
        for row, (label, key, kind) in enumerate(_BASE_EDIT_FIELDS):
            ttk.Label(base_frame, text=label).grid(row=row, column=0, sticky="e", padx=4, pady=2)
            variable, widget = self._make_widget(base_frame, kind)
            widget.grid(row=row, column=1, sticky="w", padx=4, pady=2)
            self.entries[key] = {"var": variable, "widget": widget, "kind": kind}
            if kind == "type_combo":
                widget.bind("<<ComboboxSelected>>", self._on_type_change)

        self.detail_frame = ttk.LabelFrame(container, text="Details", padding=6)
        self.detail_frame.pack(fill="x", padx=2, pady=2)

        button_row = ttk.Frame(container)
        button_row.pack(fill="x", pady=6)
        ttk.Button(button_row, text="Cancel", command=self.window.destroy).pack(side="right", padx=4)
        ttk.Button(button_row, text="Save", command=self._on_save).pack(side="right", padx=4)

        if self.record is not None:
            self._load_record(self.record)
        else:
            self.entries["asset_type"]["var"].set("Computer")
            self._rebuild_details("computer")
            self.entries["status"]["var"].set("active")

    def _on_type_change(self, _event=None):
        display = self.entries["asset_type"]["var"].get()
        asset_type = _TYPE_DISPLAY_TO_CANON.get(display)
        if asset_type:
            self._rebuild_details(asset_type)

    def _rebuild_details(self, asset_type: str):
        for child in self.detail_frame.winfo_children():
            child.destroy()
        self.detail_entries = {}
        fields = _DETAIL_EDIT_FIELDS.get(asset_type, [])
        for row, (label, key, kind) in enumerate(fields):
            ttk.Label(self.detail_frame, text=label).grid(row=row, column=0, sticky="e", padx=4, pady=2)
            variable, widget = self._make_widget(self.detail_frame, kind)
            widget.grid(row=row, column=1, sticky="w", padx=4, pady=2)
            self.detail_entries[key] = {"var": variable, "widget": widget, "kind": kind}

    def _load_record(self, record: dict):
        asset_type = record.get("asset_type")
        for key, entry in self.entries.items():
            value = record.get(key)
            if key == "asset_type":
                entry["var"].set(_TYPE_CANON_TO_DISPLAY.get(asset_type, "Computer"))
            elif value is not None:
                entry["var"].set(str(value))
        self._rebuild_details(asset_type)
        details = record.get("details") or {}
        for key, entry in self.detail_entries.items():
            value = details.get(key)
            if key == "role" and value is not None:
                entry["var"].set(_ROLE_CANON_TO_DISPLAY.get(value, ""))
            elif value is not None:
                entry["var"].set(str(value))

    def _raw(self, key: str) -> str:
        return self.entries[key]["var"].get().strip()

    def _detail_raw(self, key: str) -> str:
        entry = self.detail_entries.get(key)
        return entry["var"].get().strip() if entry else ""

    def _build_details(self, asset_type: str, model, errors: list[str]) -> dict:
        if asset_type == "computer":
            return {
                "os": normalize_text(self._detail_raw("os")),
                "cpu": normalize_text(self._detail_raw("cpu")),
                "ram_gb": parse_int(self._detail_raw("ram_gb"), "ram_gb", errors),
                "storage_gb": parse_int(self._detail_raw("storage_gb"), "storage_gb", errors),
            }
        if asset_type == "printer":
            printer_type = normalize_text(self._detail_raw("printer_type"))
            network_port = normalize_text(self._detail_raw("network_port"))
            return {
                "ip_address": parse_ip(self._detail_raw("ip_address"), "ip_address", errors),
                "printer_type": printer_type,
                "toner_model": normalize_text(self._detail_raw("toner_model")),
                "network_port": network_port,
                "is_color": derive_is_color(printer_type, model),
                "is_networked": derive_is_networked(network_port),
                "page_count": parse_int(self._detail_raw("page_count"), "page_count", errors),
            }
        if asset_type == "server":
            role_display = self._detail_raw("role")
            role = _ROLE_DISPLAY.get(role_display)
            return {
                "ip_address": parse_ip(self._detail_raw("ip_address"), "ip_address", errors),
                "os": normalize_text(self._detail_raw("os")),
                "cpu": normalize_text(self._detail_raw("cpu")),
                "cpu_cores": parse_int(self._detail_raw("cpu_cores"), "cpu_cores", errors),
                "ram_gb": parse_int(self._detail_raw("ram_gb"), "ram_gb", errors),
                "storage_gb": parse_int(self._detail_raw("storage_gb"), "storage_gb", errors),
                "rack_unit": normalize_text(self._detail_raw("rack_unit")),
                "role": role,
            }
        return {}

    def _on_save(self):
        record, errors = self._collect_record()
        if errors:
            messagebox.showerror("Validation", ";\n".join(errors), parent=self.window)
            return
        self.result = record
        self.window.destroy()

    def _collect_record(self) -> tuple[dict, list[str]]:
        errors: list[str] = []
        asset_type = _TYPE_DISPLAY_TO_CANON.get(self._raw("asset_type"))
        asset_id = normalize_asset_id(self._raw("asset_id"))
        manufacturer = normalize_text(self._raw("manufacturer"))
        model = normalize_text(self._raw("model"))

        record = {
            "asset_id": asset_id,
            "asset_type": asset_type,
            "hostname_or_name": derive_hostname(manufacturer, model, asset_id),
            "manufacturer": manufacturer,
            "model": model,
            "serial_number": normalize_text(self._raw("serial_number")),
            "department": normalize_text(self._raw("department")),
            "location": normalize_text(self._raw("location")),
            "status": normalize_status(self._raw("status")),
            "purchase_date": parse_date(self._raw("purchase_date"), "purchase_date", errors),
            "warranty_end": parse_date(self._raw("warranty_end"), "warranty_end", errors),
            "assigned_to": normalize_text(self._raw("assigned_to")),
            "details": self._build_details(asset_type, model, errors),
            "source_file": "<gui>",
            "source_line": 0,
            "imported_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        errors.extend(validate_record(record))
        return record, errors


class AssetVaultApp:
    """The main inventory manager window."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.inventory = Inventory()
        self.file_path: str | None = None
        self.dirty = False

        self.search_var = tk.StringVar()
        self.type_filter_var = tk.StringVar(value="All")
        self.status_filter_var = tk.StringVar(value="All")

        self._build_ui()
        self._refresh()

    def _build_ui(self):
        self.root.title("AssetVault - IT Inventory Manager")

        toolbar = ttk.Frame(self.root, padding=4)
        toolbar.pack(side="top", fill="x")
        ttk.Button(toolbar, text="Open CSV(s)", command=self._on_open_csv).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Load Inventory", command=self._on_load).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Save Inventory", command=self._on_save).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Add Asset", command=self._on_add).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Edit Asset", command=self._on_edit).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Delete Asset", command=self._on_delete).pack(side="left", padx=2)

        ttk.Label(toolbar, text="Search:").pack(side="left", padx=(12, 2))
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var)
        search_entry.pack(side="left", padx=2, fill="x", expand=True)
        search_entry.bind("<KeyRelease>", lambda _event: self._refresh())

        ttk.Label(toolbar, text="Type:").pack(side="left", padx=(8, 2))
        ttk.Combobox(toolbar, textvariable=self.type_filter_var, state="readonly",
                     values=["All", "Computer", "Printer", "Server"], width=10).pack(side="left", padx=2)
        ttk.Label(toolbar, text="Status:").pack(side="left", padx=(8, 2))
        ttk.Combobox(toolbar, textvariable=self.status_filter_var, state="readonly",
                     values=["All", "Active", "In-stock", "Maintenance", "Retired"], width=12).pack(side="left", padx=2)
        self.type_filter_var.trace_add("write", lambda *_: self._refresh())
        self.status_filter_var.trace_add("write", lambda *_: self._refresh())

        body = ttk.Frame(self.root)
        body.pack(side="top", fill="both", expand=True)

        table_frame = ttk.Frame(body)
        table_frame.pack(side="left", fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, columns=TABLE_COLUMNS, show="headings")
        for column in TABLE_COLUMNS:
            self.tree.heading(column, text=column.replace("_", " ").title())
            width = 90 if column in ("asset_id", "asset_type", "status") else 130
            self.tree.column(column, width=width, anchor="w")
        tree_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        tree_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=tree_y.set, xscrollcommand=tree_x.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        tree_y.grid(row=0, column=1, sticky="ns")
        tree_x.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        stats_frame = ttk.LabelFrame(body, text="Statistics", padding=6)
        stats_frame.pack(side="right", fill="y", padx=4)
        self.stats_text = tk.Text(stats_frame, width=40, height=16, state="disabled",
                                  wrap="word", font=("TkDefaultFont", 9))
        self.stats_text.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Open a CSV or load an inventory to begin.")
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w").pack(
            side="bottom", fill="x")

    def _mark_dirty(self):
        self.dirty = True
        self._sync_title()

    def _sync_title(self):
        title = "AssetVault - IT Inventory Manager"
        if self.dirty:
            title = "* " + title
        self.root.title(title)

    def _records(self) -> list[dict]:
        return [self.inventory.assets[asset_id] for asset_id in self.inventory.order]

    def _filtered_records(self) -> list[dict]:
        query = self.search_var.get().strip().lower()
        type_filter = self.type_filter_var.get()
        status_filter = self.status_filter_var.get()
        type_canon = _TYPE_DISPLAY.get(type_filter)
        status_canon = status_filter.lower() if status_filter != "All" else None

        matched = []
        for record in self._records():
            if type_canon and record.get("asset_type") != type_canon:
                continue
            if status_canon and record.get("status") != status_canon:
                continue
            if query and not self._matches_search(record, query):
                continue
            matched.append(record)
        return matched

    def _matches_search(self, record: dict, query: str) -> bool:
        searchable = [
            record.get("asset_id"),
            record.get("hostname_or_name"),
            record.get("department"),
            record.get("location"),
            record.get("assigned_to"),
        ]
        searchable.extend(str(value) for value in (record.get("details") or {}).values() if value is not None)
        return any(query in str(value).lower() for value in searchable if value is not None)

    def _refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for record in self._filtered_records():
            values = [record.get(column) if column != "details_summary" else details_summary(record)
                      for column in TABLE_COLUMNS]
            values = ["" if value is None else value for value in values]
            self.tree.insert("", "end", iid=record["asset_id"], values=values)
        self._update_stats()

    def _update_stats(self):
        records = self._records()
        total = len(records)
        type_counts = {asset_type: 0 for asset_type in ASSET_TYPES}
        status_counts = {status: 0 for status in STATUS_VALUES}
        warranty_soon = 0
        missing_location = 0
        missing_owner = 0

        today = date.today()
        for record in records:
            asset_type = record.get("asset_type")
            if asset_type in type_counts:
                type_counts[asset_type] += 1
            status = record.get("status")
            if status in status_counts:
                status_counts[status] += 1
            if record.get("location") is None:
                missing_location += 1
            if record.get("assigned_to") is None:
                missing_owner += 1
            warranty = record.get("warranty_end")
            if warranty:
                try:
                    days = (date.fromisoformat(warranty) - today).days
                    if 0 <= days <= 90:
                        warranty_soon += 1
                except ValueError:
                    pass

        lines = [f"Total assets: {total}"]
        lines.append("By type:")
        for asset_type in ASSET_TYPES:
            count = type_counts[asset_type]
            pct = (count / total * 100) if total else 0
            lines.append(f"  {asset_type}: {count} ({pct:.1f}%)")
        lines.append("By status:")
        for status in STATUS_VALUES:
            count = status_counts[status]
            pct = (count / total * 100) if total else 0
            lines.append(f"  {status}: {count} ({pct:.1f}%)")
        lines.append(f"Warranty expiring within 90 days: {warranty_soon}")
        lines.append(f"Missing location: {missing_location}")
        lines.append(f"Missing owner: {missing_owner}")

        self.stats_text.configure(state="normal")
        self.stats_text.delete("1.0", "end")
        self.stats_text.insert("1.0", "\n".join(lines))
        self.stats_text.configure(state="disabled")

        filtered = len(self._filtered_records())
        path = self.file_path or "(unsaved)"
        self.status_var.set(f"{path} | records: {total} | showing: {filtered} | "
                            f"{'unsaved changes' if self.dirty else 'saved'}")

    def _on_open_csv(self):
        paths = filedialog.askopenfilenames(
            title="Open CSV(s)", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not paths:
            return
        new_inventory, report, _rejected = convert_in_memory(list(paths))
        existing = {asset_id.casefold(): record for asset_id, record in self.inventory.assets.items()}
        accepted, merge_report = merge_for_gui(existing, new_inventory)
        for record in accepted:
            self.inventory.add_record(record)
        self._mark_dirty()
        self._refresh()
        messagebox.showinfo(
            "Import", f"Imported {report.valid} valid rows from {report.files_read} file(s).\n"
                      f"Quarantined: {report.quarantined}\n"
                      f"Added to inventory: {len(accepted)}")

    def _on_load(self):
        path = filedialog.askopenfilename(
            title="Load Inventory", filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.inventory = load_inventory(path)
        except InventoryError as error:
            messagebox.showerror("Load failed", str(error))
            return
        self.file_path = path
        self.dirty = False
        self._sync_title()
        self._refresh()

    def _on_save(self):
        if self.file_path is None:
            path = filedialog.asksaveasfilename(
                title="Save Inventory", defaultextension=".json",
                filetypes=[("JSON files", "*.json")])
            if not path:
                return
            self.file_path = path
        save_inventory(self.inventory, self.file_path)
        self.dirty = False
        self._sync_title()
        self._refresh()

    def _on_add(self):
        form = AssetForm(self.root)
        self.root.wait_window(form.window)
        if form.result is None:
            return
        record = form.result
        if record["asset_id"].casefold() in {key.casefold() for key in self.inventory.assets}:
            messagebox.showerror("Duplicate", f"Asset ID {record['asset_id']} already exists.")
            return
        self.inventory.add_record(record)
        self._mark_dirty()
        self._refresh()

    def _on_edit(self):
        asset_id = self._selected_id()
        if asset_id is None:
            return
        form = AssetForm(self.root, self.inventory.assets[asset_id])
        self.root.wait_window(form.window)
        if form.result is None:
            return
        record = form.result
        new_id = record["asset_id"]
        if new_id != asset_id and new_id in self.inventory.assets:
            messagebox.showerror("Duplicate", f"Asset ID {new_id} already exists.")
            return
        del self.inventory.assets[asset_id]
        if asset_id in self.inventory.order:
            self.inventory.order.remove(asset_id)
        self.inventory.add_record(record)
        self._mark_dirty()
        self._refresh()

    def _on_delete(self):
        asset_id = self._selected_id()
        if asset_id is None:
            return
        if not messagebox.askyesno("Delete", f"Delete asset {asset_id}?"):
            return
        self.inventory.remove_record(asset_id)
        self._mark_dirty()
        self._refresh()

    def _selected_id(self) -> str | None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select", "Select a row first.")
            return None
        return selection[0]

    def _on_close(self):
        if not self.dirty:
            self.root.destroy()
            return
        answer = messagebox.askyesnocancel("Unsaved changes", "Save changes before closing?")
        if answer is None:
            return
        if answer:
            self._on_save()
        self.root.destroy()


def merge_for_gui(existing: dict, new_inventory: Inventory):
    """Merge a freshly converted inventory into an existing dict of records."""
    from asset_core import merge_records

    records = [new_inventory.assets[asset_id] for asset_id in new_inventory.order]
    return merge_records(existing, [(record, []) for record in records])


def main() -> None:
    root = tk.Tk()
    app = AssetVaultApp(root)
    root.protocol("WM_DELETE_WINDOW", app._on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
