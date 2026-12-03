# data - CleanDesk working input

<!-- version: 1.0 -->

<!--
MODEL INSTRUCTION
BUILD ROLE: `employee_data_raw.csv` is the working copy of the professor's
input. Read it, test against it, and never write to it.
DELIVER ROLE: the baseline data sample. The final cleaned data is uploaded
from `docjar/notebin/wk10/testfiles/`, not from this folder.
-->

| File | Source | Rule |
|------|--------|------|
| `employee_data_raw.csv` | copied from `assignmentbin/employee_data_raw.csv` | read-only |

CleanDesk writes `<name>_cleaned.csv` and `failed_records.csv` beside the
file you load. Do not commit those generated files. The `.gitignore` keeps
them out.

Baseline: 1,050 data rows, 12 columns, 381 blank cells, 14 duplicate full
rows. The app must reproduce those counts, not assume them.
