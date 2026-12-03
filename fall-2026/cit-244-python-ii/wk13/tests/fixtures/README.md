# tests/fixtures/README.md - AssetVault (CIT 244 wk13)

<!-- version: 0.1 -->

These are frozen copies of the thirteen dirty and edge-case fixtures that
`generate_test_data.py --preset fixtures` produces. They are committed so
the converter tests do not depend on the generated (gitignored) tier.

Every fixture is converted alone by `convert_app.convert_paths`, and the
counts below are asserted exactly in `tests/test_fixtures.py`.

| File | Description | Expected counts |
|------|-------------|-----------------|
| `duplicate_id.csv` | two rows share one AssetTag | valid 1, duplicate_asset_id 1, quarantined 1 |
| `duplicate_content.csv` | two rows identical except AssetTag | valid 1, duplicate_record 1, quarantined 1 |
| `missing_required.csv` | one row with a blank AssetTag | valid 0, missing_required 1, quarantined 1 |
| `bad_date.csv` | one row with purchase date 2024-13-40 | valid 1, invalid_date 1, quarantined 0 |
| `bad_ip.csv` | one printer row with IP 999.1.1.1 | valid 1, invalid_ip 1, quarantined 0 |
| `unknown_type.csv` | file matching no type signature | valid 0, unknown_asset_type 1, quarantined 1 |
| `mixed_type_casing.csv` | Type column with SRV and Servers | valid 2, quarantined 0 |
| `empty.csv` | zero bytes | rows_read 0, valid 0 |
| `header_only.csv` | header with no data rows | rows_read 0, valid 0 |
| `unexpected_columns.csv` | extra Notes column, missing Location | valid 1, quarantined 0 |
| `extra_cells.csv` | one row with one extra cell | valid 1, extra_cells 1 |
| `all_problems.csv` | duplicate id, blank tag, and bad date in one file | valid 3, duplicate_asset_id 1, missing_required 1, invalid_date 1, quarantined 2 |
| `lab_machines.csv` | no type keyword in the name, missing the Storage_GB column | valid 2, category_detected 1, quarantined 0 |
