# CleanDesk: Week 10 Deliverable

<!-- version: 1.0 -->

<!--
MODEL INSTRUCTION
This is the deliverable skeleton. Fill each section only with real work and
real command output. Do not invent screenshots, test results, thoughts, or
professor quotes. Cite code as [file.py:line]. The PDF export uses the same
basename: park.jones.cleandeskwk10.pdf.
BUILD ROLE: keep the section list stable while stages land.
DELIVER ROLE: this is the main write-up handed to the professor.
-->

## 1. Header block

<!-- MODEL: fill the table. Use the real date and the actual model or
models used. List every version covered by this round. -->

| Field | Value |
|---|---|
| Course / week | CIT 244: Python II, week 10 |
| Student | Park, Jones |
| Project | CleanDesk: employee data cleaning GUI |
| Versions covered | TODO |
| Date | TODO |
| AI used | TODO |
| Environment | Python 3.13, Tkinter, standard library only, pytest through shell.nix |
| Data | `data/employee_data_raw.csv` (1,050 rows) |

## 2. Table of contents

<!-- MODEL: keep the numbering in sync with the final sections. -->

1. Header block
2. Table of contents
3. Overview
4. Code review
5. Thoughts and prompt timeline
6. Screenshots and testing
7. Test results summary
8. Limitations and reflection
9. Appendix

## 3. Overview

<!-- MODEL: two or three short paragraphs. State what this round delivered,
how many tests exist, and which issues in the raw file the app addresses.
Do not claim features that are not in the code. -->

TODO

## 4. Code review

<!-- MODEL: one numbered subsection per module and per rule group. Use
[file.py:line] references. Explain the design decision, not just the code.
Cover the generic CSV behavior and the data-safety rule. -->

### 4.1 Entry point and GUI shell

TODO

### 4.2 CSV loading and schema report

TODO

### 4.3 Issue model and detection rules

TODO

### 4.4 Auto-fix rules

TODO

### 4.5 Correction, save, and failed-record export

TODO

### 4.6 Search and filter

TODO

### 4.7 Test suite and fixtures

TODO

## 5. Thoughts and prompt timeline

<!-- MODEL: match the numbered subsections in section 4. Quote the real
prompt log from docjar/prompts.md. Keep Jar's voice in Jar's thoughts. -->

### 5.1 Setup and planning

TODO

### 5.2 Data layer

TODO

### 5.3 Detection and correction

TODO

### 5.4 Testing and packaging

TODO

## 6. Screenshots and testing

<!-- MODEL: one subsection per screenshot, chronological. Each image gets a
caption and a `docjar/notebin/wk10/imgbin/...` path. The buildplan names the
minimum set: 01-empty, 02-loaded, 03-edited, 04-filtered, 05-failed-export. -->

### 6.1 Empty state

TODO

### 6.2 Loaded raw data

TODO

### 6.3 Edited cell

TODO

### 6.4 Search and filter

TODO

### 6.5 Failed-record export

TODO

## 7. Test results summary

<!-- MODEL: paste the real pytest summary and the fixture count table.
Do not fill this from memory. -->

| Cat | Area | Representative tests | Result |
|-----|------|----------------------|--------|
| Data | Raw load | 1,050 rows, 12 columns | TODO |
| Data | Empty file | DataLoadError, no traceback | TODO |
| Data | Blank rows | skipped count | TODO |
| Schema | Missing and extra columns | schema notes | TODO |
| Rule | Missing values | error and warning split | TODO |
| Rule | Duplicates | duplicate row and duplicate id | TODO |
| Rule | Email | AT fix and invalid pattern | TODO |
| Rule | Date | format, ambiguous, invalid | TODO |
| Rule | Salary | format, negative, invalid | TODO |
| Rule | Bounds | age and performance | TODO |
| Rule | Department | known map and ambiguous code | TODO |
| Safety | Save | refuses original path | TODO |

## 8. Limitations and reflection

<!-- MODEL: state the real limitations from psd section 8. Include the
save-copy deviation, the no-drag-and-drop limitation, CSV-only scope, and
the generic-schema limits. Then add the model log and what you would do
differently. -->

TODO

## 9. Appendix

<!-- MODEL: paste the real pytest output, the problems-and-fixes table, and
the files-touched table. -->

### 9.1 pytest output

```text
TODO
```

### 9.2 Problems and fixes

| Test / symptom | What went wrong | Fix |
|---|---|---|
| TODO | TODO | TODO |

### 9.3 Files touched

| File | Version comment | Responsibility |
|---|---|---|
| TODO | TODO | TODO |

### 9.4 Reproduction commands

```bash
nix-shell
python3 park.jones.cleandesk.py
nix-shell --run 'python3 -m pytest -v'
```
