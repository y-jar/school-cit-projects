# make_charts.py - AssetVault (CIT 244 wk13)
# version: 0.9

"""Boss-facing charts for the AssetVault deliverable.

Author: Jones Park.

This module reads the real inventory and benchmark results and writes
clean, top-down PNG charts for the write-up and PDF: a one-page dashboard
of the working inventory, a scale-composition chart of the generated
15000-record benchmark inventory (5000 per type), and a benchmark takeaway
showing how sort time grows with record count. It uses the Agg backend, so
it runs headless.

Usage:
    python3 make_charts.py
    python3 make_charts.py --inventory data/inventory.json \
        --scale data/generated/benchmark/inventory.json \
        --results benchmark_results.csv --outdir docs/deliverables/imgbin
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from inventory_store import load_inventory

# BUILD ROLE: charts are generated evidence, never source data. Every number
# is computed from a real file.
# DELIVER ROLE: the executive-summary figures handed to the boss.

_TYPE_COLORS = {"computer": "#4a6da7", "printer": "#7a9cc6", "server": "#a3b7d0"}
_ALGORITHM_STYLE = {
    "bubble": {"color": "#c0504d", "linewidth": 2.0},
    "insertion": {"color": "#e08a5e", "linewidth": 2.0},
    "merge": {"color": "#4a6da7", "linewidth": 2.0},
    "quick": {"color": "#6c8ebf", "linewidth": 2.0},
    "timsort": {"color": "#2f7d32", "linewidth": 2.0},
}


def _type_counts(inventory) -> dict:
    return Counter(record.get("asset_type") for record in inventory.assets.values())


def _warranty_by_year(inventory) -> dict:
    years = Counter()
    for record in inventory.assets.values():
        warranty = record.get("warranty_end")
        if warranty and len(str(warranty)) >= 4:
            years[str(warranty)[:4]] += 1
    return dict(sorted(years.items()))


def _missing_counts(inventory) -> dict:
    missing_location = sum(1 for record in inventory.assets.values()
                           if record.get("location") is None)
    missing_owner = sum(1 for record in inventory.assets.values()
                        if record.get("assigned_to") is None)
    return {"location": missing_location, "owner": missing_owner}


def boss_dashboard(inventory, out_path: str | Path) -> Path:
    """Write a one-page, four-panel summary of the inventory."""
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    fig.suptitle("AssetVault at a glance", fontsize=16, fontweight="bold")

    types = _type_counts(inventory)
    type_names = [t for t in ("computer", "printer", "server") if types.get(t)]
    type_values = [types.get(t, 0) for t in type_names]
    ax = axes[0][0]
    if type_values and sum(type_values):
        ax.pie(type_values, labels=type_names, autopct="%1.0f%%", startangle=90,
               colors=[_TYPE_COLORS[t] for t in type_names])
        ax.axis("equal")
    ax.set_title("Assets by type", fontweight="bold")

    ax = axes[0][1]
    warranty = _warranty_by_year(inventory)
    if warranty:
        ax.bar(list(warranty.keys()), list(warranty.values()), color="#4a6da7")
        ax.set_ylabel("assets")
    else:
        ax.text(0.5, 0.5, "no warranty data", ha="center", va="center")
        ax.set_axis_off()
    ax.set_title("Warranty end by year", fontweight="bold")

    ax = axes[1][0]
    missing = _missing_counts(inventory)
    ax.bar(["missing location", "missing owner"], [missing["location"], missing["owner"]],
           color=["#c0504d", "#e08a5e"])
    ax.set_ylabel("assets")
    ax.set_title("Data completeness gaps", fontweight="bold")

    ax = axes[1][1]
    ax.axis("off")
    total = inventory.record_count()
    lines = [f"Total assets: {total}"]
    for asset_type in ("computer", "printer", "server"):
        lines.append(f"  {asset_type}: {types.get(asset_type, 0)}")
    ax.text(0.0, 0.7, "\n".join(lines), fontsize=13, va="top",
            family="monospace")

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return Path(out_path)


def scale_composition(inventory, out_path: str | Path) -> Path:
    """Write a type-composition bar chart for a large generated inventory."""
    types = _type_counts(inventory)
    names = [t for t in ("computer", "printer", "server")]
    values = [types.get(t, 0) for t in names]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(names, values, color=[_TYPE_COLORS[t] for t in names])
    ax.set_ylabel("assets")
    ax.set_title(f"Generated inventory composition ({inventory.record_count()} records)",
                 fontweight="bold")
    for index, value in enumerate(values):
        ax.text(index, value, str(value), ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return Path(out_path)


def benchmark_takeaway(results_csv: str | Path, out_path: str | Path) -> Path:
    """Write a sort-time-vs-size chart highlighting the practical winner."""
    medians = {}
    with open(results_csv, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["kind"] != "sort" or row["key"] != "asset_id":
                continue
            algorithm = row["algorithm"]
            medians.setdefault(algorithm, {})[int(row["size"])] = float(row["seconds"])

    sizes = sorted({size for values in medians.values() for size in values})
    fig, ax = plt.subplots(figsize=(7, 4))
    for algorithm, style in _ALGORITHM_STYLE.items():
        values = medians.get(algorithm, {})
        if not values:
            continue
        xs = sorted(values)
        ys = [values[size] for size in xs]
        ax.plot(xs, ys, marker="o", label=algorithm, **style)
    ax.set_yscale("log")
    ax.set_xlabel("record count")
    ax.set_ylabel("median seconds (log scale)")
    ax.set_title("Sort time vs record count (asset_id)", fontweight="bold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return Path(out_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate AssetVault boss charts.")
    parser.add_argument("--inventory", default="data/inventory.json",
                        help="working inventory JSON")
    parser.add_argument("--scale", default="data/generated/benchmark/inventory.json",
                        help="large generated inventory JSON")
    parser.add_argument("--results", default="benchmark_results.csv",
                        help="benchmark results CSV")
    parser.add_argument("--outdir", default="docs/deliverables/imgbin",
                        help="output directory")
    args = parser.parse_args(argv)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    working = load_inventory(args.inventory)
    print(boss_dashboard(working, outdir / "boss_dashboard.png"))

    if Path(args.scale).exists():
        large = load_inventory(args.scale)
        print(scale_composition(large, outdir / "scale_composition.png"))
    if Path(args.results).exists():
        print(benchmark_takeaway(args.results, outdir / "benchmark_takeaway.png"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
