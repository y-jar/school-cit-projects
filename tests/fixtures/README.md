# tests/fixtures - CleanDesk fixture contract

<!-- version: 1.3 -->

<!--
MODEL INSTRUCTION
This file is the exact test-data contract for buildplan.md stage 9. Create
each CSV with the stated contents. Then write a pytest assertion for every
expected count. Do not change a fixture to make a test pass. If a rule and a
fixture disagree, the psd wins and Jar decides.
-->

All employee fixtures use this header order:

```
employee_id,first_name,last_name,email,phone,department,hire_date,salary,age,city,state,performance_score
```

A clean row uses canonical values:

```
1,Ada,Lovelace,ada@example.com,(555) 123-4567,Sales,2020-01-02,50000.00,30,Raleigh,NC,5
```

## 1. clean_employees.csv

Three clean rows. All 12 columns are filled. IDs are unique. Emails contain
`@`. Dates are ISO. Phones are `(555) 123-4567` style. Salaries have no `$`
or commas. Ages are 18 to 100. Performance is 1 to 10. Departments use
canonical spellings.

Expected: 0 issues.

## 2. one_duplicate.csv

Three rows. Row 1 and row 3 are byte-identical. Row 2 is different.

Expected: exactly 1 `duplicate_row`. No `duplicate_id`, because the
identical-row rule takes the row and the user resolves it.

## 3. blank_rows.csv

Header, two clean rows, two fully blank lines, and one row made only of
commas.

Expected: 2 data rows, 3 blank rows skipped, 0 issues.

## 4. missing_values.csv

Two rows:

- Row 1 has a blank `first_name`, all other cells clean.
- Row 2 has a blank `performance_score`, all other cells clean.

Expected: 1 `missing_value` with severity `error` (first name), 1
`missing_value` with severity `warning` (performance score).

## 5. invalid_emails.csv

Three rows, all other cells clean:

- `deborah.hallATcompany.com`
- `not-an-email`
- `good@company.com`

Expected: 1 `email_at_sign` (auto-fixable), 1 `invalid_email` (error).

## 6. inconsistent_dates.csv

Four rows, all other cells clean:

- `22-Feb-2018`
- `04/25/2020`
- `2020-13-40`
- `01/02/2020`

Expected: 2 `date_format` (the first two), 1 `invalid_date` (the third),
1 `ambiguous_date` (the fourth, because both slash parts are 12 or less).

## 7. mixed_salary.csv

Four rows, all other cells clean:

- `$53,176.67`
- `53176.67`
- `-100`
- `abc`

Expected: 1 `salary_format` (auto-fixable), 1 `negative_salary`, 1
`invalid_salary`.

## 8. all_problems.csv

Five rows. Use all 12 columns.

- Row 1: clean.
- Row 2: exact duplicate of row 1.
- Row 3: blank `first_name`, everything else clean.
- Row 4: `not-an-email`, everything else clean.
- Row 5: `first_name` is `"  Ada  "` with extra spaces, `department` is
  `M`, `hire_date` is `22-Feb-2018`, `salary` is `$53,176.67`, `age` is
  `10`, `performance_score` is `11`, everything else clean.

Expected exact counts:

| Code | Count |
|------|-------|
| `ambiguous_department` | 1 |
| `age_out_of_range` | 1 |
| `date_format` | 1 |
| `duplicate_row` | 1 |
| `invalid_email` | 1 |
| `missing_value` | 1 |
| `performance_out_of_range` | 1 |
| `salary_format` | 1 |
| `whitespace` | 1 |

Total: 9 issues. No other code may appear.

## 9. schema_mismatch.csv

Header:

```
employee_id,first_name,email,notes
```

One row with every present cell filled.

Expected: 9 `missing_column` issues (`last_name`, `phone`, `department`,
`hire_date`, `salary`, `age`, `city`, `state`, `performance_score`) and
1 `unexpected_column` issue (`notes`). The file must load and display.

## 10. empty.csv

Zero bytes.

Expected: `DataLoadError` from `record_store.load_csv`. The GUI shows a
message and keeps the previous data.

## 11. force_clean_cases.csv

Nine rows exercise the force-clean path:

- Row 1: clean baseline.
- Row 2: exact duplicate of row 1.
- Row 3: missing first name, email supplies `Park`.
- Row 4: missing email, names supply `grace.hopper@company.com`.
- Row 5: missing first name, last name, and email. Goes to failed.
- Row 6: missing phone. Becomes the placeholder.
- Row 7: missing hire date, salary, age, performance, and a whitespace age.
- Row 8: age 10, performance 11, ambiguous date `01/02/2020`.
- Row 9: duplicate employee id 1 with different data. Gets a new id.

Expected report:

| Field | Count |
|-------|-------|
| `rows_in` | 9 |
| `rows_out` | 7 |
| `failed_rows` | 1 |
| `duplicates_removed` | 1 |
| `names_inferred` | 1 |
| `emails_inferred` | 1 |
| `phones_filled` | 1 |
| `dates_filled` | 1 |
| `dates_normalized` | 1 |
| `ambiguous_dates_resolved` | 1 |
| `salaries_filled` | 1 |
| `ages_filled` | 1 |
| `ages_clamped` | 1 |
| `performance_filled` | 1 |
| `performance_clamped` | 1 |
| `employee_ids_reassigned` | 1 |
| `whitespace_trimmed` | 1 |
| `remaining_issues` | 0 |

## Real-file baseline

`data/employee_data_raw.csv` must still assert:

- 1,050 data rows.
- 12 columns.
- 1,036 unique employee ids.
- 14 duplicate ids.
- 14 duplicate full rows.
- 381 blank cells.
- 65 blank `first_name`, 63 blank `last_name`, 43 blank `email`,
  56 blank `phone`, 16 blank `hire_date`, 47 blank `salary`,
  40 blank `age`, 51 blank `performance_score`.

Force Clean must produce 1,031 cleaned rows and 5 failed rows from the raw
file, with 0 remaining issues. The exact per-action counts are pinned in
`tests/test_force_clean.py` and printed in `force_clean_report.txt`.

The fixture CSV files now exist beside this README, and
`tests/test_fixtures.py` pins every expected count above. Do not edit a
fixture to make a test pass. If a rule and a fixture disagree, the psd wins
and Jar decides.
