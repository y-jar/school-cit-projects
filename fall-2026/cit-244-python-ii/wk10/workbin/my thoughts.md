Hi, this file holds my human thoughts.
For models i think ill keep this one loose, i will just use a mix of local and cloud. all the local models i have are mostly qwen models around 14b-30b - and the cloud i have been seeing as super useful was deepseek, it was cheaper to setup compared to other free models, and the paid versions seems pretty good for buisnesses(idk thinking like a professional dev?)

how i see the app:
- goal: create a graphical application that helps clean dirty employee data ( will be using mainly employee_data_raw.csv for testing)

What app must do:
- Load the raw employee data file
- Detect & flag problematic records (duplicates, missing values, formatting issues, etc.)
- Display those flagged records so i can see what’s wrong
- Allow corrections - let fix the problems
- Save cleaned data back to a file
- Search functionality - e.g., find all duplicate records at once
- Export uncleanable data - any issues app can’t fix go to a separate file for manual processing

overall i think this is doable, just like before i will need to prep a psd, build plan, and a prompt, a standards file for the model(s).

what the gemma-4-26B-A4B model and my own eyes see on the sample data:
- i noticed that there was one field that were missing values like names emails etc. 
- the model noticed:
```markdown
- Missing Values: Missing names, emails, phone numbers, age, or performance scores (e.g., lines 4, 5, 15, 16, 23, 27, etc.).
- Formatting Inconsistencies:
- Invalid/Outlier Data:Emails: Some use AT instead of @ (e.g., deborah.hallATcompany.com on line 6).Dates: Mixed formats: YYYY-MM-DD (line 2) vs. DD-Mon-YYYY (line 41) vs. MM/DD/YYYY (line 46) vs. DD-MMM-YYYY (line 119).Phone Numbers: Mixed formats: (xxx) xxx-xxxx vs. xxx-xxx-xxxx vs. raw digits.Salary: Some include $ and , (e.g., "$53,176.67" on line 89), which will crash numeric parsers.Case Sensitivity: Department names like HR, hr, operations, Operations, and ENGINEERING.
- String Noise: Extra whitespace in names (e.g., "  Brandon  " on line 23).Age: Extremely young (10 on line 7) or extremely old (120 on line 11, 119 on line 81) values.Performance Score: Out-of-bounds values (e.g., 10 on line 12).
- Duplicates: Need to be identified (e.g., check if employee_id or full names repeat).
```

- i have looked though the file on some of those points and i did see that happened.
- i would need to focus on those types of data states and the diff in the handling of that. ill have a model run by it and give me a module spec to get a gist of what might happen.

### plan for psd:
- **overview**: a GUI-based tool to identify and resolve inconsistencies in employee datasets or something.
- **functional requirements**(learning from classes WHAAA) per boss reqs:
  - Data Loading: Ability to select and import the CSV.
  - Error Detection Engine: Specific logic for flagging duplicates, missing values, and formatting errors.
  - GUI Interaction: Capability to view flagged rows and manually edit cell contents.
  - Search/Filter: Ability to query specific error types (e.g., "Show all invalid emails").
  - Data Persistence: Saving corrected data back to the original file.
  - Exception Handling/Export: Logic for identifying "uncleanable" records and writing them to a failed_records.csv file.
- **non-functinal requirements**
  - the ui is intuitive. error flags will be visible(red text, or highlighted data parts etc.)
  - the app handles edge cases gracefully (if a user selects a non-CSV file or a file is currently open in Excel) and ensures data integrity so the original file isn't corrupted if a crash occurs.
  - loading the file and performing searches/filters should feel near-instantaneous to the user.
- **data cleaning specifications**
  - string Standardization; Handling whitespace, case sensitivity (Legal vs legal), and common abbreviations (Mktg vs Marketing).
  - string handling; when handling stuff like abbriviations not covered but similar to multiple values like `"M" ?= Marketing / Moved`.
  - format validation
  - defining bounds for Age (18–100) and Performance Score (1–10).
- **technical stack & constraints**
  - language: Python.
  - GUI Framework: Tkinter (kinda feeling like it is simple enough for it.)
  - data manipulation Library: built-in csv module.
  - dependencies: python3(nixpkgs HAVE)
- **UX**
  - top Bar: Load/Save buttons, Search bar.
  - main Body: A spreadsheet-style view (table/grid) of the data. (if blank will show a mini menu allowing drag drop or click to open portal to files(linux based, idk how windows works anymore haha))
  - Side/Bottom Panel: Error summary/count and "Flagged Issues" list.
- **success metrics & testing plan**
  - Verification: users can input any common .csv or similar sorted data into it and expect reciving metrics and warnings/ fixing.
  - Testing Baseline: i will be using ai genrated testing for the core parts of randomization.


i will run this by a model to see so it can then generate the files for the repo so i can tweak them (if need be).
```md
Read wk9's AGENTS.md, STANDARDS.md, AIREADTHIS.md, buildplan.md, psd, README, results, prompts, and the wk10 professor prompt, my thoughts.md, and raw CSV. No files changed.
Key finding: system python3 3.13.17 has no _tkinter, but nixpkgs#python3Packages.tkinter 3.13.17 exists. wk10 needs a shell.nix; a plain venv will not provide Tkinter.
Proposed defaults
- Project root: wk10/workbin (assignmentbin stays read-only input)
- App name: CleanDesk, deliverable park.jones.cleandeskwk10.md + PDF
- Stack: Tkinter + stdlib (csv, re, datetime, decimal, pathlib), pytest from shell.nix
- Scaffold depth: runnable Tkinter shell plus documented module stubs, not a finished cleaner
- Raw data: copy assignmentbin/employee_data_raw.csv to workbin/data/; original untouched
- Git: git init only if you ask; no commit unless explicitly requested
Scaffold files and roles
File	Build role
AGENTS.md	agent rules, file-role map, scaffold checklist
STANDARDS.md	authority for layout, naming, versioning, results, commits, deliverables
AIREADTHIS.md	per-prompt checklist
buildplan.md	staged build with done-when checks and local-model handoff notes
dev-expectations.md	name/comments/test-doc requirement
README.md	run commands, module map, version notes
results.md	real run log skeleton, no invented runs
.gitignore	caches, generated cleaned/export files, backups
requirements.txt	documents stdlib-only runtime
shell.nix	Python + Tkinter + pytest environment
docjar/park.jones.psd.md	filled spec with HTML comments stating what each section must contain
docjar/promptfromprofessor.md	copied assignment brief
docjar/prompts.md	chronological prompt log template
docjar/notebin/wk10/park.jones.cleandeskwk10.md	9-section deliverable skeleton with per-section model instructions
docjar/notebin/wk10/imgbin/.gitkeep	screenshot target directory
data/employee_data_raw.csv	default input file
cleaning_rules.py	constants, Issue model, stubs for detection/fixes
record_store.py	CSV load/save/backup/export stubs
gui_app.py	Tkinter shell: top bar, treeview grid, issue panel
park.jones.cleandesk.py	entry point, name-in-filename requirement
tests/test_cleaning_rules.py	scaffold invariant tests
tests/test_record_store.py	loads raw CSV, asserts 1050 rows / 12 columns
Every code file gets the wk9-style header docstring plus BUILD ROLE and DELIVER ROLE comment blocks stating exactly what the model must implement and where it gets cited.
Build plan stages in buildplan.md
 1. Audit + environment: verify Tkinter through shell.nix, record verified issue counts.
 2. Data access: load CSV as list[dict[str, str]], preserve original ordering and blanks.
 3. Detection engine: missing values, duplicate IDs/rows, bad emails, mixed dates, phone formats, salary symbols, age bounds, performance bounds, department variants, whitespace, outlier candidates.
 4. Auto-fix: AT to @, ISO dates, phone normalization, salary to Decimal, name trim, department canonicalization.
 5. GUI shell: Load/Save/Search top bar, table body, issue summary panel, empty-state file picker.
 6. Grid + issue panel: flag highlighting, issue counts, click an issue to select its row.
 7. Edit + save: editable cells, backup original before write, save to original file.
 8. Search/filter: filter by issue type and duplicate records.
 9. Export: uncleanable rows to failed_records.csv, cleaned dataset to a separate file.
10. Tests + packaging: pytest run, screenshots, deliverable, PDF export.
Known limitation to document: stdlib Tkinter has no native drag-and-drop, so the app will use a file dialog unless a dependency is approved.
Verified data audit for the psd test baseline
- 1050 data rows, 12 columns, 1036 unique employee_ids, 14 duplicate IDs and 14 duplicate full rows.
- 381 blank cells total: first_name 65, last_name 63, email 43, phone 56, hire_date 16, salary 47, age 40, performance_score 51.
- 40 malformed emails using AT; 83 non-ISO dates among 951 ISO dates.
- Phone formats: 903 (999) 999-9999, 60 raw 10-digit, 31 999-999-9999.
- Salary: 37 values contain $ and 37 contain commas; range 134.53 to 144908.03; no negative values.
- Age: 41 values outside 18 to 100, min 10, max 120.
- Performance: all populated values are 1 to 10, none out of bounds.
- 23 raw department spellings (hr, HR, Mktg, Fin., etc.); 43 names with extra whitespace.
These counts will be labeled as scaffold audit results, not app test results.
Please confirm the defaults, especially the CleanDesk name and workbin root.
PLAN READY - reply "approve"/"go" to run all steps, "approve <n>" for just step n, or describe what to change.
```

oh and for testing i will ask it to make testing to be documented, i know models would want to add some paramiters i will miss so that might help
