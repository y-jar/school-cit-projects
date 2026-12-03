# test_benchmark_app.py - AssetVault (CIT 244 wk13)
# version: 0.6

"""Correctness tests for benchmark_app.py algorithms (not speed)."""

from benchmark_app import (
    binary_search,
    bubble_sort,
    dict_lookup,
    insertion_sort,
    key_asset_id,
    key_purchase_date,
    key_ram_gb,
    linear_search,
    merge_sort,
    quick_sort,
    run_benchmark,
    timsort,
)
from inventory_store import Inventory


def _records():
    return [
        {"asset_id": "PC3", "details": {"ram_gb": 8}, "purchase_date": "2021-01-01"},
        {"asset_id": "PC1", "details": {"ram_gb": 32}, "purchase_date": "2020-05-05"},
        {"asset_id": "SV2", "details": {"ram_gb": 64}, "purchase_date": "2023-03-10"},
        {"asset_id": "PR1", "details": {"ram_gb": None}, "purchase_date": None},
        {"asset_id": "PC2", "details": {"ram_gb": 16}, "purchase_date": "2022-12-31"},
    ]


def _key_sequence(items, key):
    return [key(item) for item in items]


def test_sort_algorithms_match_timsort_by_asset_id():
    records = _records()
    expected = _key_sequence(timsort(records, key_asset_id), key_asset_id)
    for algorithm in (bubble_sort, insertion_sort, merge_sort, quick_sort):
        assert _key_sequence(algorithm(records, key_asset_id), key_asset_id) == expected


def test_sort_algorithms_match_timsort_by_ram_gb():
    records = _records()
    expected = _key_sequence(timsort(records, key_ram_gb), key_ram_gb)
    for algorithm in (bubble_sort, insertion_sort, merge_sort, quick_sort):
        assert _key_sequence(algorithm(records, key_ram_gb), key_ram_gb) == expected


def test_sort_algorithms_match_timsort_by_purchase_date():
    records = _records()
    expected = _key_sequence(timsort(records, key_purchase_date), key_purchase_date)
    for algorithm in (bubble_sort, insertion_sort, merge_sort, quick_sort):
        assert _key_sequence(algorithm(records, key_purchase_date), key_purchase_date) == expected


def test_sort_does_not_mutate_input():
    records = _records()
    before = [key_asset_id(record) for record in records]
    bubble_sort(records, key_asset_id)
    assert [key_asset_id(record) for record in records] == before


def test_linear_search_found_and_missing():
    records = _records()
    assert linear_search(records, key_asset_id, "SV2") == 2
    assert linear_search(records, key_asset_id, "NOPE") == -1


def test_binary_search_found_and_missing():
    records = sorted(_records(), key=key_asset_id)
    assert binary_search(records, key_asset_id, "SV2") >= 0
    assert binary_search(records, key_asset_id, "NOPE") == -1


def test_dict_lookup_found_and_missing():
    records = _records()
    assets = {record["asset_id"]: record for record in records}
    assert dict_lookup(assets, "SV2") is True
    assert dict_lookup(assets, "NOPE") is False


def test_run_benchmark_returns_structured_rows():
    inventory = Inventory()
    for index, record in enumerate(_records()):
        record["source_file"] = "x.csv"
        record["source_line"] = index + 1
        inventory.add_record(record)
    rows = run_benchmark(inventory, sizes=(5,), trials=2)
    assert rows
    required = {"kind", "algorithm", "size", "key", "trial", "seconds", "found"}
    for row in rows:
        assert required <= set(row)
    assert all(row["seconds"] >= 0 for row in rows)
