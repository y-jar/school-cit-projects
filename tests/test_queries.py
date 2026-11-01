"""tests/test_queries.py - ASDSS direct-database verification suite.

Jar
CIT 244: Python II, week 9

What it does:
Checks the dealer.db facts the psd's test plan names, hitting the
database directly through the service layer, without the Flask app
running. The synthetic outlier test runs against a temporary copy of the
database so the real one is never mutated by a test run.

How to use:
    .venv/bin/python -m pytest -v
Requires dealer.db to exist (run build_db.py first if missing).
"""

# version: 1.0

import shutil
import sqlite3
from pathlib import Path

import service
from build_db import DB_PATH, connect_db
from service import Filters


def test_database_row_count() -> None:
    """psd 5.1: the complete dataset holds exactly 1,650 rows."""
    conn = connect_db()
    try:
        row = conn.execute("SELECT COUNT(*) FROM sales").fetchone()
    finally:
        conn.close()
    assert row[0] == 1650


def test_known_value_lexington_fseries_2021_01() -> None:
    """psd 5.1: Lexington, F-Series, Jan 2021 -> 53 units."""
    conn = connect_db()
    try:
        row = conn.execute(
            "SELECT units_sold FROM sales WHERE location = 'Lexington' "
            "AND model = 'F-Series' AND year = 2021 AND month = 1"
        ).fetchone()
    finally:
        conn.close()
    assert row[0] == 53


def test_fseries_is_top_model() -> None:
    """Ranking logic: F-Series leads on total units sold."""
    rankings = service.fetch_top_models(Filters())
    assert rankings[0]["model"] == "F-Series"


def test_lexington_is_top_location() -> None:
    """Ranking logic: Lexington leads on total units sold."""
    rankings = service.fetch_top_locations(Filters())
    assert rankings[0]["location"] == "Lexington"


def test_filtered_trends_q1_lexington_fseries() -> None:
    """Filters narrow to the pair and the known Q1 values 53 / 57 / 61."""
    trends = service.fetch_monthly_trends(
        Filters(location="Lexington", model="F-Series",
                from_idx=service.month_index(2021, 1),
                to_idx=service.month_index(2021, 3))
    )
    assert [entry["units"] for entry in trends] == [53, 57, 61]


def test_pristine_health_is_clean() -> None:
    """Complete curated dataset: no month gaps, nothing above 3 sigma."""
    report = service.fetch_health()
    assert report["missing_combinations"] == []
    assert report["outliers"] == []


def test_pristine_health_totals() -> None:
    """Health totals agree with the summary endpoint facts."""
    report = service.fetch_health()
    assert report["record_count"] == 1650
    assert report["total_units"] == 34208
    assert report["first_month"] == "2021-01"
    assert report["last_month"] == "2026-06"


def test_synthetic_outlier_flagged_on_db_copy(tmp_path: Path) -> None:
    """psd 5.1: an extreme seed gets flagged as a >3 sigma outlier.

    Runs against a tmp copy of dealer.db; the real database stays pristine.
    Uses the low-volume Lexington/Mustang pair where 100 units is clearly
    beyond mean + 3 sigma (session finding: 100 does not clear the bar on
    the high-volume F-Series pair).
    """
    copy_path = tmp_path / "dealer_outlier_copy.db"
    shutil.copy(DB_PATH, copy_path)
    conn = sqlite3.connect(copy_path)
    try:
        conn.execute(
            "INSERT INTO sales (year, month, location, model, units_sold) "
            "VALUES (2026, 8, 'Lexington', 'Mustang', 100)"
        )
        conn.commit()
        report = service.fetch_health(conn)
    finally:
        conn.close()

    flagged = [
        entry for entry in report["outliers"]
        if entry["location"] == "Lexington" and entry["model"] == "Mustang"
        and entry["month"] == "2026-08" and entry["units_sold"] == 100
    ]
    assert flagged, f"synthetic outlier not flagged: {report['outliers']}"
