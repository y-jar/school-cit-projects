"""tests/test_api_filters.py - ASDSS HTTP filter and edge-case tests.

Jar
CIT 244: Python II, week 9

What it does:
Covers the controller-layer behavior the direct-db suite cannot see:
query-parameter semantics (bare year ranges) and graceful payloads when a
filtered view is empty, both of which came out of browser-testing bug
reports captured in error log.md. Uses the Flask test client, no running
server needed.

How to use:
    .venv/bin/python -m pytest -v
"""

# version: 1.0

from app import app


def test_year_range_covers_whole_year() -> None:
    """/api/trends?from=2026&to=2026 must cover Jan-Jun 2026, not just Dec.

    Regression: a bare-year from bound used to map to December, which
    excluded the entire year 2026 and emptied the view.
    """
    with app.test_client() as client:
        response = client.get("/api/trends?from=2026&to=2026")
        assert response.status_code == 200
        trends = response.get_json()
    assert [entry["month"] for entry in trends] == [1, 2, 3, 4, 5, 6]
    assert all(entry["year"] == 2026 for entry in trends)


def test_forecast_on_year_range_renders_without_error() -> None:
    """The exact bug report: /api/forecast?from=2026&to=2026 used to be a
    500 IndexError on an empty (wrongly-filtered) history list."""
    with app.test_client() as client:
        response = client.get("/api/forecast?from=2026&to=2026")
        assert response.status_code == 200
        forecast = response.get_json()
    assert "error" not in forecast
    assert len(forecast["months"]) == 6
    assert len(forecast["forecast_months"]) == 12
    assert forecast["window_label"] == "based on 6 months of history"


def test_forecast_on_empty_view_is_graceful() -> None:
    """A filter matching zero rows returns a 200 with an error payload,
    never a 500 (the dashboard banner consumes forecast.error)."""
    with app.test_client() as client:
        response = client.get("/api/forecast?location=Nowhere")
        assert response.status_code == 200
        forecast = response.get_json()
    assert "error" in forecast
    assert forecast["error"]
