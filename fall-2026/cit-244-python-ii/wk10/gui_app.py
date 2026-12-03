"""gui_app.py - CleanDesk Tkinter view and controller.

Jar
CIT 244: Python II, week 10

What it does:
Builds the CleanDesk window: top bar, spreadsheet-style table, issue panel,
schema line, and status bar. It calls record_store for files and
cleaning_rules for detection. No cleaning rule lives in this module.

How to use:
    from gui_app import main
    main()

or run the entry point:
    nix-shell --run 'python3 park.jones.cleandesk.py'

BUILD ROLE:
Follow buildplan.md stages 4 to 8 and psd section 5. Keep callbacks thin.
If a callback needs a rule, add the function to cleaning_rules.py.

DELIVER ROLE:
This module is the screenshot subject and a code review subject. Keep widget
names and user-visible text stable enough to caption in the write-up.
"""

# version: 0.3

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

import cleaning_rules
import force_clean
import record_store


ISSUE_FILTERS: tuple[str, ...] = (
    "All rows",
    "All flagged rows",
    "Duplicates",
    "Missing values",
    "Invalid emails",
    "Date issues",
    "Salary issues",
    "Out of range",
    "Schema",
)

FILTER_CODES: dict[str, frozenset[str]] = {
    "Duplicates": frozenset({"duplicate_row", "duplicate_id"}),
    "Missing values": frozenset({"missing_value"}),
    "Invalid emails": frozenset({"email_at_sign", "invalid_email"}),
    "Date issues": frozenset({"date_format", "ambiguous_date", "invalid_date"}),
    "Salary issues": frozenset(
        {"salary_format", "invalid_salary", "negative_salary"}
    ),
    "Out of range": frozenset(
        {
            "invalid_age",
            "age_out_of_range",
            "invalid_performance",
            "performance_out_of_range",
        }
    ),
}


class CleanDeskApp:
    """The CleanDesk window and its callbacks."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.dataset: record_store.Dataset | None = None
        self.issues: list[cleaning_rules.Issue] = []
        self.issues_by_row: dict[int, list[cleaning_rules.Issue]] = {}
        self.table: ttk.Treeview | None = None
        self.issue_lookup: dict[str, cleaning_rules.Issue] = {}
        self.force_clean_failed_dataset: record_store.Dataset | None = None
        self.is_closing = False

        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="All rows")
        self.schema_var = tk.StringVar()
        self.summary_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.root.title("CleanDesk - Employee Data Cleaner")
        self.root.geometry("1240x760")
        self.root.minsize(900, 560)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_layout()
        self._set_empty_state()

    def _on_close(self) -> None:
        """Mark the app closed before Tk destroys the root."""

        self.is_closing = True
        try:
            self.root.destroy()
        except tk.TclError:
            return

    def _root_alive(self) -> bool:
        """Return False once the window has closed or Tk has torn down."""

        if self.is_closing:
            return False
        try:
            return bool(self.root.winfo_exists())
        except tk.TclError:
            return False

    def _show_info(self, title: str, message: str) -> None:
        """Show an info dialog only while the root still exists."""

        if not self._root_alive():
            return
        try:
            messagebox.showinfo(title, message, parent=self.root)
        except tk.TclError:
            return

    def _show_error(self, title: str, message: str) -> None:
        """Show an error dialog only while the root still exists."""

        if not self._root_alive():
            return
        try:
            messagebox.showerror(title, message, parent=self.root)
        except tk.TclError:
            return

    def _ask_yes_no(self, title: str, message: str) -> bool:
        """Return False when the window closes before the user answers."""

        if not self._root_alive():
            return False
        try:
            return bool(messagebox.askyesno(title, message, parent=self.root))
        except tk.TclError:
            return False

    def _ask_open_path(self, initial_directory: Path) -> str:
        """Ask for a CSV path, returning an empty string on close or error."""

        if not self._root_alive():
            return ""
        try:
            return filedialog.askopenfilename(
                title="Open CSV",
                initialdir=str(initial_directory),
                filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
            )
        except tk.TclError:
            return ""

    def _ask_save_path(self, title: str, default_path: Path) -> str:
        """Ask for an output path, returning an empty string on close or error."""

        if not self._root_alive():
            return ""
        try:
            return filedialog.asksaveasfilename(
                title=title,
                initialdir=str(default_path.parent),
                initialfile=default_path.name,
                defaultextension=".csv",
                filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
            )
        except tk.TclError:
            return ""

    def _ask_string(self, title: str, prompt: str, initial_value: str) -> str | None:
        """Ask for one cell value, returning None on close or error."""

        if not self._root_alive():
            return None
        try:
            return simpledialog.askstring(
                title,
                prompt,
                initialvalue=initial_value,
                parent=self.root,
            )
        except tk.TclError:
            return None

    def _build_layout(self) -> None:
        """Create the persistent widgets. The table is rebuilt per file."""

        top_bar = ttk.Frame(self.root, padding=(8, 8, 8, 4))
        top_bar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(top_bar, text="Open CSV", command=self._on_open).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        ttk.Button(
            top_bar, text="Auto-fix Safe Issues", command=self._on_auto_fix
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            top_bar, text="Force Clean All", command=self._on_force_clean
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            top_bar, text="Save Cleaned Copy", command=self._on_save_cleaned
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            top_bar, text="Export Failed Rows", command=self._on_export_failed
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            top_bar, text="Delete Selected Row", command=self._on_delete_row
        ).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Label(top_bar, text="Search:").pack(side=tk.LEFT)
        search_entry = ttk.Entry(top_bar, textvariable=self.search_var, width=24)
        search_entry.pack(side=tk.LEFT, padx=(4, 8))
        search_entry.bind("<Return>", lambda event: self._refresh())

        ttk.Label(top_bar, text="Filter:").pack(side=tk.LEFT)
        filter_box = ttk.Combobox(
            top_bar,
            textvariable=self.filter_var,
            values=ISSUE_FILTERS,
            state="readonly",
            width=18,
        )
        filter_box.pack(side=tk.LEFT, padx=(4, 0))
        filter_box.bind("<<ComboboxSelected>>", lambda event: self._refresh())

        schema_label = ttk.Label(
            self.root,
            textvariable=self.schema_var,
            padding=(8, 0, 8, 4),
            foreground="#444444",
        )
        schema_label.pack(side=tk.TOP, fill=tk.X)

        paned = ttk.Panedwindow(self.root, orient=tk.VERTICAL)
        paned.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=(0, 4))

        self.table_frame = ttk.Frame(paned)
        paned.add(self.table_frame, weight=3)

        issue_frame = ttk.Frame(paned)
        paned.add(issue_frame, weight=2)

        ttk.Label(
            issue_frame, textvariable=self.summary_var, padding=(0, 4, 0, 2)
        ).pack(side=tk.TOP, anchor=tk.W)

        issue_columns = ("line", "column", "code", "message", "severity")
        self.issue_table = ttk.Treeview(
            issue_frame, columns=issue_columns, show="headings", height=7
        )
        for column, width in zip(
            issue_columns, (60, 120, 170, 560, 80), strict=True
        ):
            self.issue_table.heading(column, text=column.title())
            self.issue_table.column(column, width=width, minwidth=50)

        issue_scroll = ttk.Scrollbar(
            issue_frame, orient=tk.VERTICAL, command=self.issue_table.yview
        )
        self.issue_table.configure(yscrollcommand=issue_scroll.set)
        self.issue_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        issue_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.issue_table.bind("<Double-1>", self._on_issue_double_click)

        status_label = ttk.Label(
            self.root, textvariable=self.status_var, padding=(8, 2, 8, 6)
        )
        status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def _set_empty_state(self) -> None:
        """Show the first-launch state."""

        self._build_table([])
        self.schema_var.set("Open a CSV to begin.")
        self.summary_var.set("No data loaded.")
        self.status_var.set("Ready.")

    def _build_table(self, columns: list[str]) -> None:
        """Rebuild the data table for the loaded header."""

        for child in self.table_frame.winfo_children():
            child.destroy()

        if not columns:
            ttk.Label(
                self.table_frame,
                text="Open a CSV file to see its rows here.",
                anchor=tk.CENTER,
            ).pack(fill=tk.BOTH, expand=True)
            self.table = None
            return

        self.table = ttk.Treeview(
            self.table_frame, columns=columns, show="headings", selectmode="browse"
        )
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=150, minwidth=80, stretch=True)

        vertical = ttk.Scrollbar(
            self.table_frame, orient=tk.VERTICAL, command=self.table.yview
        )
        horizontal = ttk.Scrollbar(
            self.table_frame, orient=tk.HORIZONTAL, command=self.table.xview
        )
        self.table.configure(
            yscrollcommand=vertical.set, xscrollcommand=horizontal.set
        )

        self.table.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.table_frame.rowconfigure(0, weight=1)
        self.table_frame.columnconfigure(0, weight=1)

        self.table.tag_configure("row_error", background="#f6d5d5")
        self.table.tag_configure("row_warning", background="#f8e9c5")
        self.table.bind("<Double-1>", self._on_table_double_click)

    def _on_open(self) -> None:
        """Ask for a CSV and load it."""

        initial_directory = (
            self.dataset.path.parent
            if self.dataset is not None and self.dataset.path is not None
            else Path("data")
        )
        selected = self._ask_open_path(initial_directory)
        if selected:
            self._load_path(Path(selected))

    def _load_path(self, path: Path) -> None:
        """Load a path and refresh the whole view."""

        try:
            dataset = record_store.load_csv(path)
        except record_store.DataLoadError as error:
            self._show_error("CleanDesk", str(error))
            return

        self.dataset = dataset
        self.force_clean_failed_dataset = None
        self._redetect()
        self._refresh()

    def _redetect(self) -> None:
        """Re-run detection against the current working rows."""

        if self.dataset is None:
            self.issues = []
            return

        self.issues = cleaning_rules.detect_issues(
            self.dataset.rows,
            self.dataset.columns,
            self.dataset.missing_columns,
            self.dataset.unexpected_columns,
            self.dataset.source_lines,
        )
        self.issues_by_row = {}
        for issue in self.issues:
            if issue.row_index is not None:
                self.issues_by_row.setdefault(issue.row_index, []).append(issue)

    def _refresh(self) -> None:
        """Rebuild the table, issue list, summary, schema line, and status."""

        if self.dataset is None:
            self._set_empty_state()
            return

        self._build_table(self.dataset.columns)
        self._insert_visible_rows()
        self._populate_issues()
        self._update_summary()
        self._update_status()

    def _matching_row_indices(self) -> list[int]:
        """Apply the search text and the issue filter to the data rows."""

        if self.dataset is None:
            return []

        search_text = self.search_var.get().strip().lower()
        filter_name = self.filter_var.get()
        codes = FILTER_CODES.get(filter_name)
        matching: list[int] = []

        for row_index, row in enumerate(self.dataset.rows):
            if search_text:
                haystack = " ".join(str(value) for value in row.values()).lower()
                if search_text not in haystack:
                    continue

            row_issues = self.issues_by_row.get(row_index, [])

            if filter_name == "All flagged rows" and not row_issues:
                continue
            if codes is not None and not any(
                issue.code in codes for issue in row_issues
            ):
                continue
            if filter_name == "Schema" and not any(
                issue.row_index is None for issue in self.issues
            ):
                continue

            matching.append(row_index)

        return matching

    def _insert_visible_rows(self) -> None:
        """Fill the table with rows that pass the current search and filter."""

        if self.dataset is None or self.table is None:
            return

        for row_index in self._matching_row_indices():
            row = self.dataset.rows[row_index]
            values = [row.get(column, "") for column in self.dataset.columns]
            row_issues = self.issues_by_row.get(row_index, [])
            tags: tuple[str, ...] = ()
            if any(
                issue.severity == cleaning_rules.SEVERITY_ERROR
                for issue in row_issues
            ):
                tags = ("row_error",)
            elif row_issues:
                tags = ("row_warning",)

            self.table.insert(
                "", tk.END, iid=str(row_index), values=values, tags=tags
            )

    def _populate_issues(self) -> None:
        """Fill the issue panel and keep an iid to Issue map."""

        for item in self.issue_table.get_children():
            self.issue_table.delete(item)
        self.issue_lookup.clear()

        for index, issue in enumerate(self.issues):
            iid = str(index)
            self.issue_table.insert(
                "",
                tk.END,
                iid=iid,
                values=(
                    issue.source_line if issue.source_line is not None else "",
                    issue.column or "",
                    issue.code,
                    issue.message,
                    issue.severity,
                ),
            )
            self.issue_lookup[iid] = issue

    def _update_summary(self) -> None:
        """Show issue totals and per-code counts above the issue panel."""

        errors = sum(
            1
            for issue in self.issues
            if issue.severity == cleaning_rules.SEVERITY_ERROR
        )
        warnings = sum(
            1
            for issue in self.issues
            if issue.severity == cleaning_rules.SEVERITY_WARNING
        )
        counts = cleaning_rules.summarize_issues(self.issues)
        count_text = ", ".join(f"{code}: {count}" for code, count in counts.items())
        self.summary_var.set(
            f"{len(self.issues)} issues | {errors} errors | {warnings} warnings"
            + (f" | {count_text}" if count_text else "")
        )

    def _update_status(self) -> None:
        """Show the file, row count, and schema notes."""

        if self.dataset is None:
            return

        path_text = (
            str(self.dataset.path) if self.dataset.path is not None else "unsaved"
        )
        self.schema_var.set(record_store.describe_schema(self.dataset))
        self.status_var.set(
            f"{path_text} | {len(self.dataset.rows)} rows | "
            f"{len(self.dataset.columns)} columns | {len(self.issues)} issues"
        )

    def _on_issue_double_click(self, event: tk.Event) -> None:
        """Jump from an issue to its row."""

        item_id = self.issue_table.identify_row(event.y)
        if not item_id:
            selected = self.issue_table.selection()
            if not selected:
                return
            item_id = selected[0]

        issue = self.issue_lookup.get(item_id)
        if issue is None:
            return
        if issue.row_index is None:
            self._show_info("Schema note", issue.message)
            return

        self.search_var.set("")
        self.filter_var.set("All rows")
        self._refresh()

        if self.table is None:
            return
        item_id = str(issue.row_index)
        if self.table.exists(item_id):
            self.table.selection_set(item_id)
            self.table.focus(item_id)
            self.table.see(item_id)

    def _on_table_double_click(self, event: tk.Event) -> None:
        """Edit the cell under the pointer."""

        if self.dataset is None or self.table is None:
            return

        row_id = self.table.identify_row(event.y)
        column_id = self.table.identify_column(event.x)
        if not row_id or not column_id:
            return

        column_position = int(column_id.replace("#", "")) - 1
        if not 0 <= column_position < len(self.dataset.columns):
            return

        column = self.dataset.columns[column_position]
        row_index = int(row_id)
        current_value = self.dataset.rows[row_index].get(column, "")
        new_value = self._ask_string(
            "Edit cell",
            f"Edit {column} (source line "
            f"{self.dataset.source_lines[row_index]}):",
            current_value,
        )
        if new_value is None:
            return
        if new_value.strip() == "" and current_value.strip() != "":
            if not self._ask_yes_no(
                "Clear cell",
                f"Set {column} to blank?",
            ):
                return

        self.dataset.rows[row_index][column] = new_value
        self._redetect()
        self._refresh()

    def _on_delete_row(self) -> None:
        """Remove the selected working row after confirmation."""

        if self.dataset is None or self.table is None:
            self._show_info("CleanDesk", "Open a CSV first.")
            return

        selected = self.table.selection()
        if not selected:
            self._show_info("CleanDesk", "Select a row to delete.")
            return

        row_index = int(selected[0])
        source_line = self.dataset.source_lines[row_index]
        if not self._ask_yes_no(
            "Delete row",
            f"Remove the row from source line {source_line} "
            "from the working set?",
        ):
            return

        del self.dataset.rows[row_index]
        del self.dataset.source_lines[row_index]
        self._redetect()
        self._refresh()

    def _on_force_clean(self) -> None:
        """Infer, normalize, deduplicate, and fill the whole working set."""

        if self.dataset is None:
            self._show_info("CleanDesk", "Open a CSV first.")
            return

        if not self._ask_yes_no(
            "Force Clean All",
            "Force Clean will infer missing values, normalize formats, "
            "remove exact duplicates, clamp bounds, and send rows with no "
            "usable name or email to failed records. Continue?",
        ):
            return

        result = force_clean.force_clean_dataset(self.dataset)
        self.dataset = result.cleaned_dataset
        self.force_clean_failed_dataset = result.failed_dataset
        self._redetect()
        self._refresh()

        report = result.report
        self.status_var.set(
            f"Force Clean: {report.rows_out} rows, "
            f"{report.duplicates_removed} duplicates removed, "
            f"{report.failed_rows} failed, "
            f"{report.remaining_issues} issues."
        )

    def _on_auto_fix(self) -> None:
        """Apply only the safe, suggested fixes."""

        if self.dataset is None:
            self._show_info("CleanDesk", "Open a CSV first.")
            return

        fixed_rows, applied = cleaning_rules.apply_auto_fixes(
            self.dataset.rows, self.issues
        )
        if applied == 0:
            self.status_var.set("No auto-fixable issues remain in the current data.")
            return

        self.dataset.rows = fixed_rows
        self._redetect()
        self._refresh()
        self.status_var.set(f"Applied {applied} safe fixes.")

    def _on_save_cleaned(self) -> None:
        """Write the working rows to a new cleaned CSV."""

        if self.dataset is None:
            self._show_info("CleanDesk", "Open a CSV first.")
            return

        default_path = (
            record_store.suggest_cleaned_path(self.dataset.path)
            if self.dataset.path is not None
            else Path("employee_data_cleaned.csv")
        )
        selected = self._ask_save_path("Save cleaned copy", default_path)
        if not selected:
            return

        try:
            written = record_store.write_cleaned_copy(
                self.dataset, Path(selected)
            )
        except (OSError, ValueError) as error:
            self._show_error("CleanDesk", str(error))
            return

        self._show_info("Saved", f"Cleaned copy written to:\n{written}")

    def _on_export_failed(self) -> None:
        """Write the rows that still have error issues."""

        if self.dataset is None:
            self._show_info("CleanDesk", "Open a CSV first.")
            return

        if (
            self.force_clean_failed_dataset is not None
            and self.force_clean_failed_dataset.rows
        ):
            failed_dataset = self.force_clean_failed_dataset
            failed_rows = set(range(len(failed_dataset.rows)))
        else:
            failed_dataset = self.dataset
            failed_rows = cleaning_rules.uncleanable_row_indices(self.issues)

        if not failed_rows:
            self._show_info(
                "Failed rows",
                "No rows currently have unresolved error issues.",
            )
            return

        default_path = record_store.suggest_failed_path(self.dataset.path)
        selected = self._ask_save_path("Export failed records", default_path)
        if not selected:
            return

        try:
            written = record_store.write_failed_records(
                failed_dataset, failed_rows, Path(selected)
            )
        except OSError as error:
            self._show_error("CleanDesk", str(error))
            return

        self._show_info(
            "Exported",
            f"{len(failed_rows)} failed rows written to:\n{written}",
        )


def main() -> None:
    """Start the Tkinter event loop."""

    root = tk.Tk()
    CleanDeskApp(root)
    root.mainloop()
