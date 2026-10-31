# prompts.md - ASDSS wk9 conversation log

<!-- chronological: each prompt is what Jar said verbatim, AIOUTPUT is a
condensed summary of the AI response (full responses live in the deliverable)
-->

<!-- version: 1.0 -->

##prompt:
read repo and understand the step one process and present the plan

##AIOUTPUT
Read STANDARDS.md, AIREADTHIS.md, AGENTS.md, buildplan.md, dev-expectations.md,
results.md, .gitignore, docjar/ contents. Mapped the AGENTS.md step 1
(Migration / scaffold) checklist against the repo: psd already filled, results.md
skeleton exists, git is initialized. Missing: requirements.txt, README.md stub;
.gitignore missing .pytest_cache. Flagged three conflicts for Jar:
(1) buildplan PRE-STEP wants an asdss/ subdirectory vs flat root per
STANDARDS.md section 1, (2) .gitignore excludes the CSV, (3) prompts log path
disagreement between AGENTS.md and AIREADTHIS.md. Proposed 6 atomic steps:
resolve layout, create requirements.txt, fix .gitignore, create README stub,
log state, baseline commit on explicit ask. Recommended flat root layout.
No files were touched in this session (plan mode, read-only).

---------------------------------

##prompt:
1. yes please,
2. csv can others no,
3. commit at end yes. and be sure to add the full record of our convo in docjar/prompts.md per aireadthis file.

##AIOUTPUT
Locked the plan: (1) keep flat repo root layout, mark buildplan.md PRE-STEP
superseded; (2) track the CSV, keep the xlsx out of git; (3) commit the scaffold
files at the end. Also confirmed the prompts log lives in docjar/prompts.md per
AIREADTHIS.md, not the notebin path in AGENTS.md. Restated the 6 atomic steps
and required the plan-approval phrase before any edits.

---------------------------------

##prompt:
yes, this works, be sure to adhear to rules and standards in aireadthis etc..

##AIOUTPUT
Approval received, switched from plan to build mode. Executing the approved
steps one at a time, each as its own change: requirements.txt, .gitignore edit,
buildplan.md supersession note, README.md stub, this prompts.md record, then the
commit. Following AIREADTHIS.md rules throughout: version comments in every
touched file, no em dashes, no commit until the commit step Jar explicitly
approved, tests and runs logged in results.md as the project moves forward.
