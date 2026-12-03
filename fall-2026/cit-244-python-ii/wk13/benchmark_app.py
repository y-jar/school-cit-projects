# benchmark_app.py - AssetVault (CIT 244 wk13)
# version: 0.6

"""Search and sort benchmark harness for the AssetVault inventory.

Author: Jones Park.

This module loads an inventory JSON and measures several search and sort
algorithms against it at several record counts. It times with
``time.perf_counter``, runs several trials per size, reports mean and
median, and writes ``benchmark_results.csv`` and ``benchmark_results.json``.
Charts are written when matplotlib is available and skipped cleanly when it
is not.

Usage:
    python3 benchmark_app.py data/inventory.json
    python3 benchmark_app.py data/generated/benchmark/inventory.json
"""

import argparse
import csv
import json
import random
import statistics
import sys
import time
from pathlib import Path

from inventory_store import load_inventory

# BUILD ROLE: the benchmark reads the inventory and measures the algorithms
# documented in psd section 9. It does not change the inventory.
# DELIVER ROLE: section 9 of the psd is implemented here.

SEARCH_ALGORITHMS = ("linear_id", "binary_id", "dict_id", "linear_field")
SORT_ALGORITHMS = ("bubble", "insertion", "merge", "quick", "timsort")
SORT_KEYS = ("asset_id", "ram_gb", "purchase_date")
DEFAULT_SIZES = (100, 500, 1000, 2500, 5000)
DEFAULT_TRIALS = 5

sys.setrecursionlimit(20000)


# --- key selectors ----------------------------------------------------------

def key_asset_id(record: dict) -> str:
    return record.get("asset_id") or ""


def key_ram_gb(record: dict) -> int:
    value = (record.get("details") or {}).get("ram_gb")
    return value if isinstance(value, int) else -1


def key_purchase_date(record: dict) -> str:
    return record.get("purchase_date") or ""


def key_location(record: dict) -> str:
    return record.get("location") or ""


KEY_SELECTORS = {
    "asset_id": key_asset_id,
    "ram_gb": key_ram_gb,
    "purchase_date": key_purchase_date,
}


# --- search algorithms ------------------------------------------------------

def linear_search(items: list, key, target) -> int:
    """Return the index of the first match, or -1."""
    for index, item in enumerate(items):
        if key(item) == target:
            return index
    return -1


def binary_search(items: list, key, target) -> int:
    """Return the index of a match in a key-sorted list, or -1."""
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        value = key(items[mid])
        if value == target:
            return mid
        if value < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def dict_lookup(assets: dict, target) -> bool:
    return target in assets


# --- sort algorithms --------------------------------------------------------

def bubble_sort(items: list, key) -> list:
    result = list(items)
    count = len(result)
    for index in range(count):
        for position in range(count - index - 1):
            if key(result[position]) > key(result[position + 1]):
                result[position], result[position + 1] = result[position + 1], result[position]
    return result


def insertion_sort(items: list, key) -> list:
    result = list(items)
    for index in range(1, len(result)):
        current = result[index]
        position = index - 1
        while position >= 0 and key(result[position]) > key(current):
            result[position + 1] = result[position]
            position -= 1
        result[position + 1] = current
    return result


def merge_sort(items: list, key) -> list:
    result = list(items)
    if len(result) <= 1:
        return result
    middle = len(result) // 2
    left = merge_sort(result[:middle], key)
    right = merge_sort(result[middle:], key)
    merged = []
    left_index = right_index = 0
    while left_index < len(left) and right_index < len(right):
        if key(left[left_index]) <= key(right[right_index]):
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1
    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


def quick_sort(items: list, key) -> list:
    result = list(items)
    _quick_lomuto(result, 0, len(result) - 1, key)
    return result


def _quick_lomuto(items: list, low: int, high: int, key) -> None:
    if low >= high:
        return
    pivot_index = _median_of_three_index(items, low, high, key)
    items[pivot_index], items[high] = items[high], items[pivot_index]
    pivot = key(items[high])
    store = low
    for scan in range(low, high):
        if key(items[scan]) < pivot:
            items[store], items[scan] = items[scan], items[store]
            store += 1
    items[store], items[high] = items[high], items[store]
    _quick_lomuto(items, low, store - 1, key)
    _quick_lomuto(items, store + 1, high, key)


def _median_of_three_index(items: list, low: int, high: int, key) -> int:
    middle = (low + high) // 2
    low_key = key(items[low])
    middle_key = key(items[middle])
    high_key = key(items[high])
    if (low_key <= middle_key <= high_key) or (high_key <= middle_key <= low_key):
        return middle
    if (middle_key <= low_key <= high_key) or (high_key <= low_key <= middle_key):
        return low
    return high


def timsort(items: list, key) -> list:
    return sorted(items, key=key)


SORT_IMPLEMENTATIONS = {
    "bubble": bubble_sort,
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
    "timsort": timsort,
}


# --- measurement ------------------------------------------------------------

def _sample(records: list, size: int, rng: random.Random) -> list:
    if len(records) <= size:
        return list(records)
    return rng.sample(records, size)


def run_benchmark(inventory, sizes=DEFAULT_SIZES, trials=DEFAULT_TRIALS, seed=244):
    """Run every search and sort measurement and return result rows."""
    assets = inventory.assets
    records = [assets[asset_id] for asset_id in inventory.order]
    rng = random.Random(seed)
    rows: list[dict] = []

    for size in sizes:
        sample = _sample(records, size, rng)
        rng.shuffle(sample)
        sorted_sample = sorted(sample, key=key_asset_id)
        if len(records) < size:
            print(f"note: size {size} exceeds inventory; using all {len(records)} records")

        target_id = sample[len(sample) // 2].get("asset_id")
        location_target = next((r.get("location") for r in sample if r.get("location")), None)

        for trial in range(trials):
            timed = time.perf_counter()
            found = linear_search(sample, key_asset_id, target_id) >= 0
            rows.append({
                "kind": "search", "algorithm": "linear_id", "size": size,
                "key": "asset_id", "trial": trial,
                "seconds": time.perf_counter() - timed, "found": found,
            })

            timed = time.perf_counter()
            found = binary_search(sorted_sample, key_asset_id, target_id) >= 0
            rows.append({
                "kind": "search", "algorithm": "binary_id", "size": size,
                "key": "asset_id", "trial": trial,
                "seconds": time.perf_counter() - timed, "found": found,
            })

            timed = time.perf_counter()
            found = dict_lookup(assets, target_id)
            rows.append({
                "kind": "search", "algorithm": "dict_id", "size": size,
                "key": "asset_id", "trial": trial,
                "seconds": time.perf_counter() - timed, "found": found,
            })

            if location_target is not None:
                timed = time.perf_counter()
                found = linear_search(sample, key_location, location_target) >= 0
                rows.append({
                    "kind": "search", "algorithm": "linear_field", "size": size,
                    "key": "location", "trial": trial,
                    "seconds": time.perf_counter() - timed, "found": found,
                })

        for key_name in SORT_KEYS:
            key = KEY_SELECTORS[key_name]
            for algorithm in SORT_ALGORITHMS:
                implementation = SORT_IMPLEMENTATIONS[algorithm]
                for trial in range(trials):
                    timed = time.perf_counter()
                    implementation(sample, key)
                    rows.append({
                        "kind": "sort", "algorithm": algorithm, "size": size,
                        "key": key_name, "trial": trial,
                        "seconds": time.perf_counter() - timed, "found": "",
                    })

    return rows


def summarize(rows: list[dict]) -> dict:
    """Group rows by kind, algorithm, key, and size, and report mean/median."""
    grouped: dict[tuple, list[float]] = {}
    for row in rows:
        group = (row["kind"], row["algorithm"], row["key"], row["size"])
        grouped.setdefault(group, []).append(row["seconds"])
    summary = {}
    for group, seconds in grouped.items():
        kind, algorithm, key, size = group
        summary[group] = {
            "kind": kind, "algorithm": algorithm, "key": key, "size": size,
            "mean": statistics.mean(seconds),
            "median": statistics.median(seconds),
        }
    return summary


def print_tables(rows: list[dict]) -> None:
    summary = summarize(rows)
    sizes = sorted({row["size"] for row in rows})
    for kind in ("search", "sort"):
        print(f"\n=== {kind} ===")
        header = f"{'algorithm':<14} {'key':<14} " + " ".join(
            f"{size:>10}" for size in sizes)
        print(header)
        for algorithm in (SEARCH_ALGORITHMS if kind == "search" else SORT_ALGORITHMS):
            for key_name in (("asset_id", "location") if kind == "search" else SORT_KEYS):
                values = []
                for size in sizes:
                    entry = summary.get((kind, algorithm, key_name, size))
                    values.append(f"{entry['median'] * 1000:>10.3f}" if entry else f"{'':>10}")
                print(f"{algorithm:<14} {key_name:<14} " + " ".join(values))
        print("(times in milliseconds, median of trials)")


def write_results(rows: list[dict], out_prefix: str) -> None:
    csv_path = Path(f"{out_prefix}.csv")
    json_path = Path(f"{out_prefix}.json")
    fields = ["kind", "algorithm", "size", "key", "trial", "seconds", "found"]
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    with open(json_path, "w", encoding="utf-8") as handle:
        summary_data = sorted(
            summarize(rows).values(),
            key=lambda entry: (entry["kind"], entry["algorithm"], entry["key"], entry["size"]),
        )
        json.dump({"rows": rows, "summary": summary_data}, handle, indent=2)
    print(f"wrote {csv_path} and {json_path}")


def render_charts(rows: list[dict], out_prefix: str) -> None:
    """Write runtime-vs-size charts when matplotlib is available."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available; skipping charts")
        return

    summary = summarize(rows)
    available_sizes = sorted({row["size"] for row in rows})
    for kind in ("search", "sort"):
        plt.figure()
        algorithms = SEARCH_ALGORITHMS if kind == "search" else SORT_ALGORITHMS
        for algorithm in algorithms:
            key_name = "asset_id"
            sizes = []
            medians = []
            for size in available_sizes:
                entry = summary.get((kind, algorithm, key_name, size))
                if entry:
                    sizes.append(size)
                    medians.append(entry["median"])
            if sizes:
                plt.plot(sizes, medians, marker="o", label=algorithm)
        plt.xlabel("record count")
        plt.ylabel("median seconds")
        plt.title(f"{kind} runtime vs record count")
        plt.legend()
        path = Path(f"{out_prefix}_{kind}.png")
        plt.savefig(path)
        plt.close()
        print(f"wrote {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark AssetVault search and sort.")
    parser.add_argument("inventory", help="path to the inventory JSON")
    parser.add_argument("--sizes", type=int, nargs="*", default=None,
                        help="record counts to benchmark")
    parser.add_argument("--trials", type=int, default=DEFAULT_TRIALS,
                        help="trials per algorithm per size")
    parser.add_argument("--out", default="benchmark_results",
                        help="output file prefix")
    args = parser.parse_args(argv)

    inventory = load_inventory(args.inventory)
    sizes = tuple(args.sizes) if args.sizes else DEFAULT_SIZES

    start = time.perf_counter()
    rows = run_benchmark(inventory, sizes=sizes, trials=args.trials)
    elapsed = time.perf_counter() - start

    print_tables(rows)
    write_results(rows, args.out)
    render_charts(rows, args.out)
    print(f"total benchmark time: {elapsed:.2f}s over {len(rows)} trials")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
