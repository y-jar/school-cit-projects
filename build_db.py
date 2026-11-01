"""build_db.py - ASDSS data ingestion module.

Jar
CIT 244: Python II, week 9

What it does:
Builds and reloads the local SQLite database (dealer.db) from a CSV of
dealership sales. Read-only for humans, runnable without the Flask app.

CSV contract (one header row):
Year, Month, Location, Model, Units_Sold
Month must be 1..12. Units_Sold must be an integer >= 0. Duplicate keys
(Year, Month, Location, Model) are skipped on insert.

How to use:
    .venv/bin/python build_db.py
First run inserts every valid row; reruns are idempotent (0 inserted,
skipped rows reported again, since the UNIQUE table key makes dedup free).
"""

# version: 1.1

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH: Path = Path("dealer.db")
CSV_PATH: Path = Path("data/sales.csv")

# Expected CSV columns, order matters for the positional zip below
REQUIRED_COLUMNS: tuple[str, ...] = (
    "Year", "Month", "Location", "Model", "Units_Sold",
)

CREATE_SALES_TABLE: str = """
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK(month BETWEEN 1 AND 12),
    location TEXT NOT NULL,
    model TEXT NOT NULL,
    units_sold INTEGER NOT NULL CHECK(units_sold >= 0),
    UNIQUE(year, month, location, model)
);
"""


def connect_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    # default row access by column name so query modules can use row["field"]
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(CREATE_SALES_TABLE)
    return conn


def validate_and_import(
    csv_path: Path, conn: sqlite3.Connection, mode: str = "append"
) -> dict[str, int]:
    """Validate every CSV row, then load it into sales under one of three modes.

    mode: "append" inserts-or-ignores on duplicate keys (idempotent default),
    "overwrite" uses INSERT OR REPLACE so an existing key gets the new value,
    "replace_all" wipes the table first and reloads every valid row.

    Kept as one factored function on purpose: the Flask /import route in
    app.py must reuse this exact function, not a second copy of the logic.

    Returns a summary dict: rows_read, rows_inserted, rows_skipped, rows_rejected.
    Skipped = valid row whose key already existed (append only). Rejected =
    failed validation.
    """
    if mode not in ("append", "overwrite", "replace_all"):
        raise ValueError(f"unknown import mode: {mode}")
    rows_read = rows_inserted = rows_skipped = rows_rejected = 0
    rejected_samples: list[str] = []

    # dtype=str keeps raw text so bad numerics fail validation here
    # instead of pandas silently coercing them to NaN
    dataframe = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    missing = set(REQUIRED_COLUMNS) - set(dataframe.columns)
    if missing:
        raise ValueError(f"CSV header mismatch, missing: {sorted(missing)}")

    insert_sql: str
    if mode == "overwrite":
        # OR REPLACE: same key becomes an update to the newer units value
        insert_sql = (
            "INSERT OR REPLACE INTO sales "
            "(year, month, location, model, units_sold) VALUES (?, ?, ?, ?, ?)"
        )
    else:
        insert_sql = (
            "INSERT OR IGNORE INTO sales "
            "(year, month, location, model, units_sold) VALUES (?, ?, ?, ?, ?)"
        )

    if mode == "replace_all":
        conn.execute("DELETE FROM sales")

    for index, row in dataframe.iterrows():
        rows_read += 1
        values = [str(row[column]).strip() for column in REQUIRED_COLUMNS]
        year_text, month_text, location, model, units_text = values

        rejection_reason: str | None = None
        if not all(values):
            rejection_reason = "empty field"
        else:
            try:
                year_number = int(year_text)
                month_number = int(month_text)
                units_number = int(units_text)
                if not 1 <= month_number <= 12:
                    rejection_reason = f"month out of range: {month_text}"
                elif units_number < 0:
                    rejection_reason = f"negative units: {units_text}"
            except ValueError:
                rejection_reason = (
                    f"non-numeric value in Year/Month/Units: "
                    f"{year_text}, {month_text}, {units_text}"
                )

        if rejection_reason is not None:
            rows_rejected += 1
            if len(rejected_samples) < 5:
                rejected_samples.append(f"line {index + 2}: {rejection_reason}")
            continue

        cursor = conn.execute(
            insert_sql,
            (year_number, month_number, location, model, units_number),
        )
        # wrote = 1 for INSERT, OR REPLACE, and skip-free modes; rowcount is
        # 0 only when the IGNORE clause matched an existing key (append mode)
        if cursor.rowcount == 1:
            rows_inserted += 1
        else:
            rows_skipped += 1

    conn.commit()

    for sample in rejected_samples:
        print(f"  rejected -> {sample}")

    return {
        "rows_read": rows_read,
        "rows_inserted": rows_inserted,
        "rows_skipped": rows_skipped,
        "rows_rejected": rows_rejected,
    }


def main() -> None:
    conn = connect_db()
    try:
        summary = validate_and_import(CSV_PATH, conn)
        total_rows = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    finally:
        conn.close()
    print(
        f"summary: read {summary['rows_read']}, "
        f"inserted {summary['rows_inserted']}, "
        f"skipped {summary['rows_skipped']}, "
        f"rejected {summary['rows_rejected']}, "
        f"db now holds {total_rows} rows"
    )


if __name__ == "__main__":
    main()
