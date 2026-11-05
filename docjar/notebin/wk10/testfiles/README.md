# testfiles - CleanDesk upload folder

<!-- version: 1.2 -->

<!--
MODEL INSTRUCTION
BUILD ROLE: create the fixtures in tests/fixtures/ first, run the suite,
then copy the exact files here for upload.
DELIVER ROLE: the professor opens this folder to see every test CSV and the
final cleaned data. Do not put temporary or machine-specific files here.
-->

Expected contents before submission:

| File | Source | Purpose |
|------|--------|---------|
| `clean_employees.csv` | `tests/fixtures/` | clean baseline |
| `one_duplicate.csv` | `tests/fixtures/` | duplicate row case |
| `blank_rows.csv` | `tests/fixtures/` | blank row case |
| `missing_values.csv` | `tests/fixtures/` | missing value case |
| `invalid_emails.csv` | `tests/fixtures/` | email case |
| `inconsistent_dates.csv` | `tests/fixtures/` | date case |
| `mixed_salary.csv` | `tests/fixtures/` | salary case |
| `all_problems.csv` | `tests/fixtures/` | combined case |
| `schema_mismatch.csv` | `tests/fixtures/` | missing and extra columns |
| `empty.csv` | `tests/fixtures/` | empty file case |
| `force_clean_cases.csv` | `tests/fixtures/` | force-clean case file |
| `employee_data_cleaned.csv` | `force_clean.py` | final cleaned data, 1,031 rows |
| `employee_data_manual_autofix.csv` | earlier app output | 1,050-row auto-fix comparison |
| `failed_records.csv` | `force_clean.py` | 5 identity-less rows |
| `force_clean_report.txt` | `force_clean.py` | exact force-clean counts |

Rules:

- The fixture contents must match `tests/fixtures/README.md`.
- The cleaned CSV must come from a real app run, not a hand edit.
- Keep the original `data/employee_data_raw.csv` in `data/`. Do not copy
  it here unless the deliverable instructions ask for it.
- Update `results.md` with the run that produced the cleaned CSV.
- The ten fixture CSVs and `force_clean_cases.csv` are copied here.
- The final cleaned CSV is the Force Clean output, not a hand edit.
- The manual auto-fix CSV is kept beside it for comparison only.
