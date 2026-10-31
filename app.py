"""app.py - ASDSS web frame.

Jar
CIT 244: Python II, week 9

What it does:
Flask application shell for the Auto Sales Decision Support System. This
stage renders the dashboard frame only; API endpoints, import, and health
views land in later build stages.

How to use:
    .venv/bin/flask --app app run --debug
then open http://localhost:5000
"""

# version: 1.0

from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def dashboard() -> str:
    # frame stage: no data wired yet, later stages call the service layer
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)
