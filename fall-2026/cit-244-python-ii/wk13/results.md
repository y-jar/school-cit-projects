# AssetVault Test Results Log

Version: v0.10 | Latest run: 2026-11-25 | Runner: nix-shell --run 'python3 -m pytest -v' | 164/164 passed

<!-- version: 0.10 -->

<!--
MODEL INSTRUCTION
This file is the full life-cycle test log. Newest run at the top.
BUILD ROLE: append a real run after every test execution.
DELIVER ROLE: the appendix evidence for the write-up.
Never invent a run, a pass count, or command output.
-->

## v0.10 run - 2026-11-25 (latest, 164/164 passed)

Cleanup before submission. Regenerated the benchmark tier at 5000 entries
per type (15000 records) so the sort and search tests run against files that
meet the professor's 5000-entry requirement. `generate_test_data.py` now
writes 5000 rows per type for the benchmark preset (removed the 2000/1500/
1500 split), the converter rebuilt the 15000-record `benchmark/inventory.json`,
and the benchmark re-ran in 47.39s over 475 trials. Removed stray generated
outputs from `provided.info/` and `data/`, and deleted duplicate screenshot
working files. Renamed one generator test to assert 5000 rows per file.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| generator | benchmark tier per file | test_benchmark_preset_writes_5000_per_file | PASSED |
| full suite | all modules | 164 tests | PASSED |

Live run (real):

```text
$ python3 generate_test_data.py --preset benchmark --seed 244
(5001 lines each: Computers.csv, Printers.csv, Servers.csv)

$ python3 convert_app.py data/generated/benchmark/*.csv --out data/generated/benchmark/inventory.json
(valid: 15000, quarantined: 0, storage converted: 5000)

$ python3 benchmark_app.py data/generated/benchmark/inventory.json
(total benchmark time: 47.39s over 475 trials)
```

```text
============================= 164 passed in 0.66s ==============================
```

## Thoughts (Jar)

- [AI INPUT] Confirm the benchmark CSVs now read 5000 rows each and the
  write-up and PDF reflect the 15000-record inventory before exporting.

## v0.9 run - 2026-11-25 (archived, 164/164 passed)

Stage 10 added boss-facing charts, tidied the write-up, and produced a clean
PDF. `make_charts.py` renders the dashboard, scale composition, and benchmark
takeaway charts from real data; `tests/test_make_charts.py` adds 3 smoke
tests. The PDF builds with pandoc + xelatex.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| charts | PNG output | test_boss_dashboard_writes_png, test_benchmark_takeaway_writes_png | PASSED |

No failed tests this version.

Live run (real):

```text
$ python3 make_charts.py
docs/deliverables/imgbin/boss_dashboard.png
docs/deliverables/imgbin/scale_composition.png
docs/deliverables/imgbin/benchmark_takeaway.png
```

```text
$ pandoc park.jones.assetvaultwk13.md -o park.jones.assetvaultwk13.pdf \
    --pdf-engine=xelatex -H pdf_style.tex --toc --toc-depth=2
(runs clean; writes a 2768158-byte PDF 1.7)
```

```text
============================= 164 passed in 0.59s ==============================
```

## Thoughts (Jar)

- [AI INPUT] Check the PDF renders the tables and images cleanly, then
  export the final CherryTree node.

## v0.8 run - 2026-11-25 (archived, 161/161 passed)

Stage 9 addressed Jar's feedback: popup focus hardening, a dark theme, scored
asset-type auto-detection with a chooser fallback, and CSV and SQL export.
A 13th fixture (`lab_machines.csv`, a near-miss computer file) proves the
scored detection. Full suite now 161 tests.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| detect | near-miss signature, unknown | test_detect_signature_near_miss_computer, test_detect_file_types_unknown | PASSED |
| fixtures | auto-category count | test_frozen_fixture_lab_machines_records_detected_type | PASSED |
| export | CSV round-trip, SQL in sqlite | test_export_csv_round_trip, test_export_sql_executes_in_sqlite | PASSED |
| generator | thirteen fixtures | test_fixtures_tier_creates_thirteen_files | PASSED |

No failed tests this version.

Headless smoke checks (real, run on the host display):

```text
records: 15
export csv wrote: asset_id,asset_type,hostname_or_name,...
info parent is root: True
deleted (15->): 15 14
askyesno parent is root: True
import info: Imported 2 valid rows from 1 file(s). | ... | Categories auto-detected: 1
detected_types: {'lab_machines.csv': 'computer'}
stats has auto-detected: True
```

Full-suite summary (real):

```text
============================= 161 passed in 0.15s ==============================
```

The popup focus behavior and the dark theme cannot be verified headlessly,
so Jar re-tested the popups on Mango.

## Thoughts (Jar)

- [AI INPUT] Confirm whether the popups now appear on Mango without pressing
  space, and whether the dark theme is comfortable enough.
- [AI INPUT] Anything to adjust about the auto-category chooser or the SQL
  and CSV export before the deliverable is finalized?

## v0.7 run - 2026-11-25 (archived, 153/153 passed)

Stage 7 froze the twelve dirty fixtures under `tests/fixtures/` with a
README that documents each expected count, and added `tests/test_fixtures.py`
with exact-count assertions for the provided files, the generated small set,
and every fixture. A safety test proves the converter never changes the
provided inputs.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| fixtures | exact counts | test_frozen_fixture_counts (12 cases) | PASSED |
| safety | provided unchanged | test_converter_never_writes_to_provided | PASSED |
| counts | provided and small | test_provided_files_exact_counts, test_generated_small_set_exact_counts | PASSED |

No failed tests this version.

Full-suite summary (real):

```text
============================= 153 passed in 0.15s ==============================
```

## Thoughts (Jar)

- noticed some instability on button action for exiting, i seem to need to
  press space when wanting to see the pop up show up. bit weird to see.
  Looking around i cant seem to figure it out. but lets see what the model
  finds, it was probibly simple. This issue arises for all widgets that need
  a pop up.
- side notes:
  - also lets change the colors to something a bit more darker. the
    brightness is a bit hard to see
  - lets also impliment an auto catagory thing. so it can pick up catagory
    types automatically incase files wernt spelled correctly when imported
    and then saved to an inventory (show in stats specifically what catagory
    was changed. and if not changed force user to edit and rename or
    confirm. add export feature for sql or other.

## v0.6 run - 2026-11-25 (archived, 136/136 passed)

Stage 6 landed `benchmark_app.py` and `tests/test_benchmark_app.py`. The
harness measures three searches and five sorts over 100 to 5000 records.
Correctness tests assert every sort returns the same key order as Timsort
and that each search finds present and missing targets. The real benchmark
ran against `data/generated/benchmark/inventory.json` (5000 records) in
47.83s over 475 trials and wrote `benchmark_results.csv`,
`benchmark_results.json`, and two PNG charts.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| sort | equal order vs Timsort | test_sort_algorithms_match_timsort_by_asset_id | PASSED |
| search | found and missing | test_linear_search_found_and_missing, test_dict_lookup_found_and_missing | PASSED |
| harness | structured rows | test_run_benchmark_returns_structured_rows | PASSED |

Failed tests this version and their fixes:

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| test_sort_algorithms_match_timsort_by_ram_gb / _by_purchase_date | Quick sort used a Hoare-style partition with the pivot value taken out of the low index, so equal-key lists mis-sorted | Rewrote quick sort with a median-of-three Lomuto partition |

Live run (real, median milliseconds):

```text
=== search ===
algorithm      key                   100        500       1000       2500       5000
linear_id      asset_id            0.003      0.011      0.024      0.065      0.146
binary_id      asset_id            0.001      0.001      0.001      0.002      0.002
dict_id        asset_id            0.000      0.000      0.000      0.000      0.000
linear_field   location            0.000      0.000      0.000      0.000      0.000

=== sort ===
algorithm      key                   100        500       1000       2500       5000
bubble         asset_id            0.430     11.759     51.251    335.259   1470.182
bubble         ram_gb              0.692     18.400     75.802    527.109   2251.278
bubble         purchase_date       0.419     11.171     47.227    318.357   1369.205
insertion      asset_id            0.213      5.811     24.967    160.981    667.850
insertion      ram_gb              0.311      7.623     32.570    199.849    836.558
insertion      purchase_date       0.162      4.001     16.287    104.857    422.362
merge          asset_id            0.097      0.610      1.319      3.783      8.276
merge          ram_gb              0.124      0.791      1.746      4.991     11.064
merge          purchase_date       0.095      0.594      1.299      3.758      8.169
quick          asset_id            0.053      0.378      0.877      2.478      5.664
quick          ram_gb              0.116      1.784      6.582     41.131    162.938
quick          purchase_date       0.151      2.714     10.411     56.550    240.362
timsort        asset_id            0.005      0.038      0.099      0.308      0.732
timsort        ram_gb              0.008      0.039      0.081      0.267      0.604
timsort        purchase_date       0.006      0.034      0.082      0.248      0.523
```

Full-suite summary (real):

```text
============================= 136 passed in 0.13s ==============================
```

## Thoughts (Jar)

- [AI INPUT] Quick sort degrades on ram_gb (only 64/128/256) and
  purchase_date because low-cardinality keys unbalance the pivot. Worth a
  sentence in the write-up analysis.

## v0.5 run - 2026-11-25 (archived, 128/128 passed)

Stage 5 landed `gui_app.py` and `park.jones.assetvault.py`. The GUI window
builds, loads the 15-record inventory, searches, filters, and shows
statistics. A small addition exposed `derive_is_color`,
`derive_is_networked`, and `derive_hostname` on `asset_core.py` so the form
derives those values from one place, and `convert_app.convert_in_memory`
was split out so the GUI can import CSVs without writing a file. Added 3
pure `details_summary` tests.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| gui | details summary | test_details_summary_computer, test_details_summary_printer | PASSED |

No failed tests this version.

Headless smoke checks (real, run on the host display):

```text
imports ok
entry point compiles
window built, records: 0
records: 15
search MATH101 matches: 2
type Server matches: 5
status Active matches: 15
stats contains total: True
errors: []
record id/type: PC9999 computer
hostname: Dell OptiPlex 7090
details: {'os': 'Windows 11', 'cpu': 'Intel i7', 'ram_gb': 16, 'storage_gb': 512}
```

Full-suite summary (real):

```text
============================= 128 passed in 0.12s ==============================
```

A screenshot was captured to `docs/deliverables/imgbin/gui_main.png`. This
model cannot view images, so Jar should confirm the window is visible in the
capture and replace it if the full-screen capture caught other windows.

## Thoughts (Jar)

- [AI INPUT] Check the GUI screenshot and confirm the layout and the
  add/edit form look right before the benchmark stage.

## v0.4 run - 2026-11-25 (archived, 125/125 passed)

Stage 4 landed `inventory_store.py`, `convert_app.py`, and their tests. The
converter reads the three provided CSVs and produces 15 valid records, a
zero-quarantine report, and a JSON that reloads with 15 records. Every
dirty fixture produces the documented count. A small refinement removed the
`rows_read` increment from `asset_core.merge_records` so the converter owns
that count without double counting.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| store | add/remove, round-trip, errors | test_save_and_load_round_trip, test_load_mismatched_keys_and_order_raises | PASSED |
| convert | provided files, rejected file | test_provided_files_convert_to_15_records, test_provided_files_write_empty_rejected | PASSED |
| fixtures | quarantine counts | test_fixture_duplicate_id, test_fixture_all_problems | PASSED |

Failed tests this version and their fixes:

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| test_fixture_all_problems | Row five reused the row-one content, so it was quarantined as duplicate_record and valid was 2, not 3 | Gave the fifth fixture row distinct content so the fixture demonstrates duplicate id, missing required, and bad date only |
| test_fixture_mixed_type_casing, test_fixture_unexpected_columns | Helpers converted before generating fixtures | `_convert_fixture` now generates the fixtures tier first |

Live run (converter report, real):

```text
$ python3 convert_app.py provided.info/inventory.provided/*.csv --out data/inventory.json
Import order: Computers.csv, Printers.csv, Servers.csv
files read: 3
rows read: 15
valid: 15
skipped blank: 0
quarantined: 0
duplicate asset_id: 0
duplicate record: 0
missing required: 0
unknown asset type: 0
invalid date: 0
invalid ip: 0
invalid number: 0
invalid boolean: 0
missing detail key: 0
unexpected field: 0
slash dates: 0
extra cells: 0
storage converted: 5
inventory written: data/inventory.json
```

Live run (pytest summary, real):

```text
============================= 125 passed in 0.11s ==============================
```

## Thoughts (Jar)

- [AI INPUT] The converter now reproduces the 15-record contract. Anything
  about the quarantine report format that should change before the GUI?

## v0.3 run - 2026-11-25 (archived, 104/104 passed)

Stage 3 landed `generate_test_data.py` and `tests/test_generate_test_data.py`.
The generator emits the small, benchmark, and fixture tiers with the exact
legacy headers, and a fixed seed reproduces byte-identical files. The full
suite now runs 104 tests. Generated the real tiers with
`--preset all --seed 244`: small 500 rows per type (1500 total), benchmark
2000/1500/1500 (5000 total), and twelve fixtures.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| tier | counts and headers | test_generate_tier_writes_500_rows, test_headers_match_provided | PASSED |
| preset | small and benchmark | test_small_preset_produces_three_files, test_benchmark_preset_total_is_5000 | PASSED |
| determinism | same and different seed | test_same_seed_is_deterministic, test_different_seed_changes_output | PASSED |
| fixtures | twelve files, edge cases | test_fixtures_tier_creates_twelve_files, test_empty_fixture_is_zero_bytes | PASSED |

No failed tests this version.

Live run (full output, `nix-shell --run 'python3 -m pytest -v'`):

```text
collecting ... collected 104 items
...
tests/test_generate_test_data.py::test_generate_tier_writes_500_rows PASSED [ 90%]
tests/test_generate_test_data.py::test_headers_match_provided PASSED     [ 91%]
tests/test_generate_test_data.py::test_small_preset_produces_three_files PASSED [ 92%]
tests/test_generate_test_data.py::test_benchmark_preset_total_is_5000 PASSED [ 93%]
tests/test_generate_test_data.py::test_same_seed_is_deterministic PASSED [ 94%]
tests/test_generate_test_data.py::test_different_seed_changes_output PASSED [ 95%]
tests/test_generate_test_data.py::test_fixtures_tier_creates_twelve_files PASSED [ 96%]
tests/test_generate_test_data.py::test_empty_fixture_is_zero_bytes PASSED [ 97%]
tests/test_generate_test_data.py::test_header_only_fixture_has_one_line PASSED [ 98%]
tests/test_generate_test_data.py::test_duplicate_id_fixture_shares_tag PASSED [ 99%]
tests/test_generate_test_data.py::test_extra_cells_fixture_row_is_wider PASSED [100%]

============================= 104 passed in 0.09s ==============================
```

## Thoughts (Jar)

- [AI INPUT] Do the generated values look realistic enough, and are the
  fixture edge cases the right ones before the converter is built on them?

## v0.2 run - 2026-11-25 (archived, 93/93 passed)

Stage 2 landed `asset_core.py` and `tests/test_asset_core.py`. The shared
module now owns the unified schema, the normalization and validation
helpers, the row builder, the duplicate content fingerprint, the import
report, and the first-wins merge logic. The three provided CSVs map to
records with the exact psd key sets.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| schema | base fields, types, status, detail keys | test_base_fields_match_psd, test_type_detail_fields_match_psd | PASSED |
| normalize | type, text, id, status, role | test_normalize_asset_type, test_normalize_status, test_normalize_role | PASSED |
| parse | date, ip, int, bool, storage | test_parse_date_slash_is_month_first, test_parse_ip_invalid_records_error, test_storage_tb_to_gb_whole | PASSED |
| build | computer, printer, server mapping | test_build_record_computer, test_build_record_printer_derived_fields, test_build_record_server_storage_converted | PASSED |
| validate | structural checks | test_validate_record_accepts_valid_record, test_validate_record_missing_detail_key | PASSED |
| collisions | first-wins, duplicate content, missing id | test_merge_records_first_wins, test_merge_records_duplicate_content | PASSED |
| provided | exact key mapping | test_provided_csv_maps_with_exact_keys, test_provided_servers_storage_converted | PASSED |

Failed tests this version and their fixes:

| Test / symptom | What went wrong | Fix |
|----------------|-----------------|-----|
| test_provided_servers_storage_converted | Asserted every server row converted to 4096 GB, but the rows use Storage_TB 4, 8, 12, 16, 4 | Assert `storage_gb == round(float(Storage_TB) * 1024)` per row |

Live run (full output):

```text
============================= test session starts ==============================
platform linux -- Python 3.13.17, pytest-9.0.3, pluggy-1.6.0 -- /nix/store/rhyrm7qpj8gxnyansyhr71df2lnzfc4x-python3-3.13.17-env/bin/python3
cachedir: .pytest_cache
rootdir: /home/jar/kilnjar/vaults-jar/school/fall 2026/CIT 244: Python II/wk13
collecting ... collected 93 items

tests/test_asset_core.py::test_base_fields_match_psd PASSED              [  1%]
tests/test_asset_core.py::test_asset_types_and_status_values PASSED      [  2%]
tests/test_asset_core.py::test_type_detail_fields_match_psd PASSED       [  3%]
tests/test_asset_core.py::test_normalize_asset_type[computer-computer] PASSED [  4%]
tests/test_asset_core.py::test_normalize_asset_type[Computers-computer] PASSED [  5%]
tests/test_asset_core.py::test_normalize_asset_type[PC-computer] PASSED  [  6%]
tests/test_asset_core.py::test_normalize_asset_type[pcs-computer] PASSED [  7%]
tests/test_asset_core.py::test_normalize_asset_type[Workstation-computer] PASSED [  8%]
tests/test_asset_core.py::test_normalize_asset_type[desktop-computer] PASSED [  9%]
tests/test_asset_core.py::test_normalize_asset_type[LAPTOP-computer] PASSED [ 10%]
tests/test_asset_core.py::test_normalize_asset_type[printer-printer] PASSED [ 11%]
tests/test_asset_core.py::test_normalize_asset_type[Printers-printer] PASSED [ 12%]
tests/test_asset_core.py::test_normalize_asset_type[server-server] PASSED [ 13%]
tests/test_asset_core.py::test_normalize_asset_type[SERVERS-server] PASSED [ 15%]
tests/test_asset_core.py::test_normalize_asset_type[SRV-server] PASSED   [ 16%]
tests/test_asset_core.py::test_normalize_asset_type[srvr-server] PASSED  [ 17%]
tests/test_asset_core.py::test_normalize_asset_type[  computer  -computer] PASSED [ 18%]
tests/test_asset_core.py::test_normalize_asset_type[network device-None] PASSED [ 19%]
tests/test_asset_core.py::test_normalize_asset_type[-None] PASSED        [ 20%]
tests/test_asset_core.py::test_normalize_asset_type[None-None] PASSED    [ 21%]
tests/test_asset_core.py::test_normalize_text_trims_and_collapses PASSED [ 22%]
tests/test_asset_core.py::test_normalize_text_empty_becomes_none PASSED  [ 23%]
tests/test_asset_core.py::test_normalize_asset_id_trims PASSED           [ 24%]
tests/test_asset_core.py::test_normalize_asset_id_empty_becomes_none PASSED [ 25%]
tests/test_asset_core.py::test_normalize_status[active-active] PASSED    [ 26%]
tests/test_asset_core.py::test_normalize_status[in use-active] PASSED    [ 27%]
tests/test_asset_core.py::test_normalize_status[deployed-active] PASSED  [ 29%]
tests/test_asset_core.py::test_normalize_status[in stock-in-stock] PASSED [ 30%]
tests/test_asset_core.py::test_normalize_status[spare-in-stock] PASSED   [ 31%]
tests/test_asset_core.py::test_normalize_status[maintenance-maintenance] PASSED [ 32%]
tests/test_asset_core.py::test_normalize_status[repair-maintenance] PASSED [ 33%]
tests/test_asset_core.py::test_normalize_status[retired-retired] PASSED  [ 34%]
tests/test_asset_core.py::test_normalize_status[disposed-retired] PASSED [ 35%]
tests/test_asset_core.py::test_normalize_status[None-active] PASSED      [ 36%]
tests/test_asset_core.py::test_normalize_status[bogus-active] PASSED     [ 37%]
tests/test_asset_core.py::test_normalize_role[Yes-virtualization_host] PASSED [ 38%]
tests/test_asset_core.py::test_normalize_role[true-virtualization_host] PASSED [ 39%]
tests/test_asset_core.py::test_normalize_role[1-virtualization_host] PASSED [ 40%]
tests/test_asset_core.py::test_normalize_role[No-standalone] PASSED      [ 41%]
tests/test_asset_core.py::test_normalize_role[false-standalone] PASSED   [ 43%]
tests/test_asset_core.py::test_normalize_role[0-standalone] PASSED       [ 44%]
tests/test_asset_core.py::test_normalize_role[maybe-None] PASSED         [ 45%]
tests/test_asset_core.py::test_normalize_role[-None] PASSED              [ 46%]
tests/test_asset_core.py::test_normalize_role[None-None] PASSED          [ 47%]
tests/test_asset_core.py::test_parse_date_iso PASSED                     [ 48%]
tests/test_asset_core.py::test_parse_date_slash_is_month_first PASSED    [ 49%]
tests/test_asset_core.py::test_parse_date_day_month_name PASSED          [ 50%]
tests/test_asset_core.py::test_parse_date_invalid_records_error PASSED   [ 51%]
tests/test_asset_core.py::test_parse_date_empty_is_none_without_error PASSED [ 52%]
tests/test_asset_core.py::test_parse_ip_valid_canonical PASSED           [ 53%]
tests/test_asset_core.py::test_parse_ip_invalid_records_error PASSED     [ 54%]
tests/test_asset_core.py::test_parse_ip_empty_is_none PASSED             [ 55%]
tests/test_asset_core.py::test_parse_int_valid PASSED                    [ 56%]
tests/test_asset_core.py::test_parse_int_invalid[16.0] PASSED            [ 58%]
tests/test_asset_core.py::test_parse_int_invalid[16 GB] PASSED           [ 59%]
tests/test_asset_core.py::test_parse_int_invalid[True] PASSED            [ 60%]
tests/test_asset_core.py::test_parse_int_invalid[abc] PASSED             [ 61%]
tests/test_asset_core.py::test_parse_int_invalid[-5] PASSED              [ 62%]
tests/test_asset_core.py::test_parse_int_empty_is_none PASSED            [ 63%]
tests/test_asset_core.py::test_parse_bool_true[yes] PASSED               [ 64%]
tests/test_asset_core.py::test_parse_bool_true[true] PASSED              [ 65%]
tests/test_asset_core.py::test_parse_bool_true[1] PASSED                 [ 66%]
tests/test_asset_core.py::test_parse_bool_true[y] PASSED                 [ 67%]
tests/test_asset_core.py::test_parse_bool_true[YES] PASSED               [ 68%]
tests/test_asset_core.py::test_parse_bool_true[True] PASSED              [ 69%]
tests/test_asset_core.py::test_parse_bool_false[no] PASSED               [ 70%]
tests/test_asset_core.py::test_parse_bool_false[false] PASSED            [ 72%]
tests/test_asset_core.py::test_parse_bool_false[0] PASSED                [ 73%]
tests/test_asset_core.py::test_parse_bool_false[n] PASSED                [ 74%]
tests/test_asset_core.py::test_parse_bool_invalid_records_error PASSED   [ 75%]
tests/test_asset_core.py::test_storage_tb_to_gb_whole PASSED             [ 76%]
tests/test_asset_core.py::test_storage_tb_to_gb_fractional_rounds PASSED [ 77%]
tests/test_asset_core.py::test_storage_tb_to_gb_invalid_records_error PASSED [ 78%]
tests/test_asset_core.py::test_build_record_computer PASSED              [ 79%]
tests/test_asset_core.py::test_build_record_printer_derived_fields PASSED [ 80%]
tests/test_asset_core.py::test_build_record_server_storage_converted PASSED [ 81%]
tests/test_asset_core.py::test_build_record_counts_slash_date PASSED     [ 82%]
tests/test_asset_core.py::test_validate_record_accepts_valid_record PASSED [ 83%]
tests/test_asset_core.py::test_validate_record_missing_asset_id PASSED   [ 84%]
tests/test_asset_core.py::test_validate_record_unknown_type PASSED       [ 86%]
tests/test_asset_core.py::test_validate_record_missing_detail_key PASSED [ 87%]
tests/test_asset_core.py::test_validate_record_unexpected_detail_key PASSED [ 88%]
tests/test_asset_core.py::test_validate_record_bad_ip PASSED             [ 89%]
tests/test_asset_core.py::test_record_fingerprint_ignores_asset_id_and_provenance PASSED [ 90%]
tests/test_asset_core.py::test_merge_records_first_wins PASSED           [ 91%]
tests/test_asset_core.py::test_merge_records_duplicate_content PASSED    [ 92%]
tests/test_asset_core.py::test_merge_records_missing_asset_id PASSED     [ 93%]
tests/test_asset_core.py::test_merge_records_accumulates_field_errors PASSED [ 94%]
tests/test_asset_core.py::test_import_report_error_code_suffix_stripped PASSED [ 95%]
tests/test_asset_core.py::test_provided_csv_maps_with_exact_keys[Computers-computer] PASSED [ 96%]
tests/test_asset_core.py::test_provided_csv_maps_with_exact_keys[Printers-printer] PASSED [ 97%]
tests/test_asset_core.py::test_provided_csv_maps_with_exact_keys[Servers-server] PASSED [ 98%]
tests/test_asset_core.py::test_provided_servers_storage_converted PASSED [100%]

============================= 93 passed in 0.03s ==============================
```

## Thoughts (Jar)

- [AI INPUT] The base and detail schema is now locked in code. Did any
  normalization rule feel too strict or too loose before the generator and
  converter build on it?

## v0.1 run - not run (scaffold, archived)

The v0.1 scaffold added the authority docs, the product specification, the
build plan, and the per-stage prompt-log standard. No application code or
tests existed yet, so there was no test run to record.

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| none | scaffold only | no tests exist yet | not run |

## Thoughts (Jar)

- [AI INPUT] What felt clear or unclear about the schema and the four-part
  split?
- [AI INPUT] What do you want to change before `asset_core.py` starts?
