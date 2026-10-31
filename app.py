"""app.py - ASDSS web frame and JSON API.

Jar
CIT 244: Python II, week 9

What it does:
Flask application for the Auto Sales Decision Support System. Routes:
- GET /                  dashboard view
- GET /api/summary       totals, record count, date range
- GET /api/trends        monthly aggregates, optional filters
- GET /api/top-models    model ranking by units
- GET /api/top-locations location ranking by units
- GET /api/forecast      SMA series + linear trend projection
- GET /api/health        missing months and outlier report
All API routes accept location, model, from, to query params where noted.

How to use:
    .venv/bin/flask --app app run --debug
then open http://localhost:5000
"""

# version: 1.1

from flask import Flask, Response, jsonify, request, render_template

import service

app = Flask(__name__)


def _filters_from_args() -> service.Filters:
    """Translate query params into a service Filters object.

    from/to accept "YYYY" or "YYYY-MM" strings; anything unparsable
    contributes no bound so the dashboard never crashes on bad input.
    """
    def month_bound(text: str | None) -> int | None:
        if not text:
            return None
        parts = text.split("-")
        try:
            year = int(parts[0])
            month = int(parts[1]) if len(parts) > 1 else 12
        except ValueError:
            return None
        return service.month_index(year, month) if 1 <= month <= 12 else None

    return service.Filters(
        location=request.args.get("location") or None,
        model=request.args.get("model") or None,
        from_idx=month_bound(request.args.get("from")),
        to_idx=month_bound(request.args.get("to")),
    )


@app.route("/")
def dashboard() -> str:
    # frame stage: no data wired yet, later stages call the service layer
    return render_template("dashboard.html")


@app.route("/api/summary")
def api_summary() -> Response:
    return jsonify(service.fetch_summary(_filters_from_args()))


@app.route("/api/trends")
def api_trends() -> Response:
    return jsonify(service.fetch_monthly_trends(_filters_from_args()))


@app.route("/api/top-models")
def api_top_models() -> Response:
    return jsonify(service.fetch_top_models(_filters_from_args()))


@app.route("/api/top-locations")
def api_top_locations() -> Response:
    return jsonify(service.fetch_top_locations(_filters_from_args()))


@app.route("/api/forecast")
def api_forecast() -> Response:
    return jsonify(service.build_forecast(_filters_from_args()))


@app.route("/api/health")
def api_health() -> Response:
    # dataset-wide report, intentionally unfiltered
    return jsonify(service.fetch_health())


if __name__ == "__main__":
    app.run(debug=True)
