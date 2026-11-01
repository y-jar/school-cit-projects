"""service.py - ASDSS query layer between the database and the views.

Jar
CIT 244: Python II, week 9

What it does:
Owns every read query against dealer.db so the Flask routes stay
logic-free. Views get plain json-ready Python types out.

Endpoints served:
- /api/summary       -> fetch_summary
- /api/trends        -> fetch_monthly_trends
- /api/top-models    -> fetch_top_models
- /api/top-locations -> fetch_top_locations
- /api/forecast      -> build_forecast (rolling SMA + numpy linear regression)
- /api/health        -> fetch_health (missing months, > 3 sigma outliers)
"""

# version: 1.3

import sqlite3
from dataclasses import dataclass

import numpy as np
import pandas as pd

from build_db import connect_db

# how many months the forecast advances past the last observed month
FORECAST_HORIZON_MONTHS: int = 12


@dataclass
class Filters:
    """Shared query filters: None fields are simply not bound into SQL."""

    location: str | None = None
    model: str | None = None
    from_idx: int | None = None   # month index (year*12 + month - 1), inclusive
    to_idx: int | None = None


def month_index(year: int, month: int) -> int:
    # single monotone number per calendar month keeps BETWEEN bounds simple
    return year * 12 + (month - 1)


def _split_month_index(month_index: int) -> tuple[int, int]:
    return month_index // 12, month_index % 12 + 1


def _build_and_query(filters: Filters, body: str, tail: str,
                     params_extra: list[object] | None = None) -> tuple[str, list[object]]:
    """Compose `body` + filtered WHERE + `tail`; returns (sql, params)."""
    where_parts: list[str] = []
    params: list[object] = []
    if filters.location:
        where_parts.append("location = ?")
        params.append(filters.location)
    if filters.model:
        where_parts.append("model = ?")
        params.append(filters.model)
    if filters.from_idx is not None:
        where_parts.append("(year * 12 + (month - 1)) >= ?")
        params.append(filters.from_idx)
    if filters.to_idx is not None:
        where_parts.append("(year * 12 + (month - 1)) <= ?")
        params.append(filters.to_idx)
    sql = body + (" WHERE " + " AND ".join(where_parts) if where_parts else "") + tail
    return sql, params


def fetch_summary(filters: Filters) -> dict[str, object]:
    conn = connect_db()
    try:
        sql, params = _build_and_query(
            filters,
            "SELECT COUNT(*), COALESCE(SUM(units_sold), 0), "
            "COALESCE(MIN(year * 12 + (month - 1)), 0), "
            "COALESCE(MAX(year * 12 + (month - 1)), 0) FROM sales",
            "",
        )
        count, total_units, first_idx, last_idx = conn.execute(sql, params).fetchone()
    finally:
        conn.close()
    first_year, first_month = _split_month_index(first_idx)
    last_year, last_month = _split_month_index(last_idx)
    return {
        "record_count": count,
        "total_units": total_units,
        "first_month": f"{first_year}-{first_month:02d}" if count else None,
        "last_month": f"{last_year}-{last_month:02d}" if count else None,
    }


def fetch_monthly_trends(filters: Filters) -> list[dict[str, int]]:
    conn = connect_db()
    try:
        sql, params = _build_and_query(
            filters,
            "SELECT year, month, SUM(units_sold) AS units, COUNT(*) AS rows_in_group FROM sales",
            " GROUP BY year, month ORDER BY year, month",
        )
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [
        {"year": row["year"], "month": row["month"],
         "units": row["units"], "rows": row["rows_in_group"]}
        for row in rows
    ]


def fetch_top_models(filters: Filters) -> list[dict[str, object]]:
    conn = connect_db()
    try:
        sql, params = _build_and_query(
            filters,
            "SELECT model, SUM(units_sold) AS units FROM sales",
            " GROUP BY model ORDER BY SUM(units_sold) DESC",
        )
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [{"model": row["model"], "units": row["units"]} for row in rows]


def fetch_top_locations(filters: Filters) -> list[dict[str, object]]:
    conn = connect_db()
    try:
        sql, params = _build_and_query(
            filters,
            "SELECT location, SUM(units_sold) AS units FROM sales",
            " GROUP BY location ORDER BY SUM(units_sold) DESC",
        )
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [{"location": row["location"], "units": row["units"]} for row in rows]


def build_forecast(filters: Filters) -> dict[str, object]:
    """Rolling SMAs plus a linear least-squares trend projection.

    Fits numpy.polyfit(x, units, 1) on monthly history, then walks the
    fitted line FORECAST_HORIZON_MONTHS past the last observed month so
    the projection keeps the trend instead of flattening.
    """
    history: list[dict[str, int]] = fetch_monthly_trends(filters)

    if not history:
        # empty filtered view: report it instead of crashing on history[0]
        return {
            "error": "No data matches the selected filters, nothing to forecast.",
        }

    units_series = pd.Series([entry["units"] for entry in history])
    sma3 = units_series.rolling(window=3, min_periods=1).mean().round(1)
    sma12 = units_series.rolling(window=12, min_periods=1).mean().round(1)

    first_idx = month_index(history[0]["year"], history[0]["month"])
    # regress on position so the projection simply extends the fitted line
    slope, intercept = np.polyfit(np.arange(len(history), dtype=float), units_series.values, 1)

    x_future = np.arange(len(history), len(history) + FORECAST_HORIZON_MONTHS, dtype=float)
    projected = np.polyval((slope, intercept), x_future).round(1)

    def month_labels(indices: np.ndarray) -> list[str]:
        labels: list[str] = []
        for pos in indices.astype(int):
            year, month = _split_month_index(first_idx + pos)
            labels.append(f"{year}-{month:02d}")
        return labels

    observed_labels = month_labels(np.arange(len(history)))
    future_labels = month_labels(x_future)

    return {
        "window_label": f"based on {len(history)} months of history",
        "months": observed_labels,
        "units": [entry["units"] for entry in history],
        "sma3": sma3.tolist(),
        "sma12": sma12.tolist(),
        "forecast_months": future_labels,
        "forecast_units": projected.tolist(),
        "slope_per_month": round(float(slope), 2),
    }


def fetch_filtered_rows(filters: Filters) -> list[dict[str, object]]:
    """Raw rows of the current filtered view, for the CSV export route."""
    conn = connect_db()
    try:
        sql, params = _build_and_query(
            filters,
            "SELECT year, month, location, model, units_sold FROM sales",
            " ORDER BY year, month, location, model",
        )
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()
    return [
        {
            "Year": row["year"], "Month": row["month"],
            "Location": row["location"], "Model": row["model"],
            "Units_Sold": row["units_sold"],
        }
        for row in rows
    ]


def fetch_health(conn: sqlite3.Connection | None = None) -> dict[str, object]:
    """Dataset-wide integrity report: counts, coverage, gaps, outliers.

    Completeness: every (location, model) pair must have one row for every
    month between the dataset's first and last observed month.
    Outliers: units_sold more than 3 population sigmas from the pair mean.
    conn: optional open connection so tests can run against a db copy;
    defaults to the real dealer.db.
    """
    if conn is None:
        conn = connect_db()
        owned = True
    else:
        owned = False
    try:
        # positional unpack: works whether or not the caller set a Row factory
        rows = conn.execute(
            "SELECT location, model, year, month, units_sold FROM sales "
            "ORDER BY location, model, year, month"
        ).fetchall()
    finally:
        if owned:
            conn.close()

    months_seen: dict[tuple[str, str], set[int]] = {}
    for location, model, year, month, units_sold in rows:
        pair_key = (location, model)
        months_seen.setdefault(pair_key, set()).add(month_index(year, month))

    missing: list[dict[str, object]] = []
    for (location, model), seen in sorted(months_seen.items()):
        first_idx, last_idx = min(seen), max(seen)
        gap_months = [
            f"{_split_month_index(idx)[0]}-{_split_month_index(idx)[1]:02d}"
            for idx in range(first_idx, last_idx + 1) if idx not in seen
        ]
        if gap_months:
            missing.append({
                "location": location, "model": model,
                "missing_count": len(gap_months), "missing_months": gap_months,
            })

    frame = pd.DataFrame(
        [(location, model, year, month, units_sold)
         for location, model, year, month, units_sold in rows],
        columns=["location", "model", "year", "month", "units_sold"],
    )
    # population std per pair: flag rows beyond mean + 3 sigma
    frame["pair_mean"] = frame.groupby(["location", "model"])["units_sold"].transform("mean")
    frame["pair_std"] = frame.groupby(["location", "model"])["units_sold"].transform(lambda s: s.std(ddof=0) if len(s) > 1 else 0)
    outliers = frame[frame["units_sold"] > frame["pair_mean"] + 3 * frame["pair_std"]]

    count = len(frame)
    total_units = int(frame["units_sold"].sum())
    first_idx, last_idx = (min(min(s) for s in months_seen.values()),
                           max(max(s) for s in months_seen.values()))
    first_year, first_month = _split_month_index(first_idx)
    last_year, last_month = _split_month_index(last_idx)

    return {
        "record_count": count,
        "total_units": total_units,
        "first_month": f"{first_year}-{first_month:02d}" if count else None,
        "last_month": f"{last_year}-{last_month:02d}" if count else None,
        "missing_combinations": missing,
        "outliers": [
            {
                "location": row.location, "model": row.model,
                "month": f"{row.year}-{row.month:02d}",
                "units_sold": int(row.units_sold),
                "pair_mean": round(float(row.pair_mean), 1),
                "pair_std": round(float(row.pair_std), 1),
            }
            for row in outliers.itertuples()
        ],
    }
