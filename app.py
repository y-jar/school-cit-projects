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
- GET /import            csv upload page
- GET /health            data health report page
- GET /export/csv        download of the current filtered view
- POST /import           upload handler reusing validate_and_import()
All API routes accept location, model, from, to query params where noted.

How to use:
    .venv/bin/flask --app app run --debug
then open http://localhost:5000
"""

# version: 1.4

import io
import os
import tempfile
from pathlib import Path

import pandas as pd
from flask import (Flask, Response, flash, jsonify, redirect, render_template,
                   request, url_for)
from markupsafe import Markup

import service
from build_db import connect_db, validate_and_import

app = Flask(__name__)

# flash() messages ride on the session, which needs a key. The fallback is
# a dev teaching value, never real credentials: set ASDSS_SECRET_KEY to
# override anywhere this runs seriously.
app.config["SECRET_KEY"] = os.environ.get("ASDSS_SECRET_KEY", "asdss-dev-2026-fallback")


def _filters_from_args() -> service.Filters:
    """Translate query params into a service Filters object.

    from/to accept "YYYY" or "YYYY-MM" strings. A bare year means the whole
    year: the from bound defaults to January, the to bound to December.
    Anything unparsable contributes no bound so the dashboard never
    crashes on bad input.
    """
    def month_bound(text: str | None, default_month: int) -> int | None:
        if not text:
            return None
        parts = text.split("-")
        try:
            year = int(parts[0])
            month = int(parts[1]) if len(parts) > 1 else default_month
        except ValueError:
            return None
        return service.month_index(year, month) if 1 <= month <= 12 else None

    return service.Filters(
        location=request.args.get("location") or None,
        model=request.args.get("model") or None,
        from_idx=month_bound(request.args.get("from"), default_month=1),
        to_idx=month_bound(request.args.get("to"), default_month=12),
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


@app.route("/health")
def health_page() -> str:
    # dataset-wide integrity report, intentionally unfiltered
    return render_template("health.html", report=service.fetch_health())


@app.route("/export/csv")
def export_csv() -> Response:
    # export exactly the current filtered view, never the whole table
    rows = service.fetch_filtered_rows(_filters_from_args())
    frame = pd.DataFrame(rows, columns=["Year", "Month", "Location", "Model", "Units_Sold"])
    buffer = io.StringIO()
    frame.to_csv(buffer, index=False)
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=asdss_export.csv"},
    )


@app.route("/import", methods=["GET", "POST"])
def import_csv() -> Response:
    # the critical buildplan constraint lives here: this route imports
    # validate_and_import() from build_db.py, it never re-implements
    # validation on its own
    if request.method == "POST":
        upload = request.files.get("file")
        if upload is None or upload.filename == "":
            flash(Markup("No file selected: choose a .csv file first."))
            return redirect(url_for("import_csv"))

        overwrite = request.form.get("overwrite") is not None
        replace_all = request.form.get("replace_all") is not None
        # replace_all wins when both boxes are ticked: oldest data loses
        mode = "replace_all" if replace_all else ("overwrite" if overwrite else "append")

        # save to a temp path so validate_and_import() can read like a file
        with tempfile.NamedTemporaryFile(
            suffix=".csv", prefix="asdss_upload_", delete=False
        ) as temp_file:
            upload.save(temp_file.name)
            temporary_path = Path(temp_file.name)

        try:
            conn = connect_db()
            try:
                summary = validate_and_import(temporary_path, conn, mode=mode)
            finally:
                conn.close()
        except Exception as error_message:
            flash(Markup(f"Import failed: {error_message}"))
            return redirect(url_for("import_csv"))
        finally:
            temporary_path.unlink(missing_ok=True)

        flash(Markup(
            f"<b>Import summary: added {summary['rows_inserted']} / "
            f"skipped {summary['rows_skipped']} / "
            f"rejected {summary['rows_rejected']}</b>"
        ))
        return redirect(url_for("import_csv"))

    return render_template("import.html")


if __name__ == "__main__":
    app.run(debug=True)
