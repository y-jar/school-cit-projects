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

Commit landed as 972bbdc (project: requirements + readme + prompts + ignore
cleanup). Catch during the commit: the xlsx was already git-tracked from an
earlier commit, which contradicted the csv-yes-others-no rule, so it was
untracked with git rm --cached (file kept on disk). Reported setup complete
and announced the next stage per buildplan: Setup (venv, pip, freeze), then
the data layer.

---------------------------------

##prompt:
yes this is all works as i planned it out. proceed :)

##AIOUTPUT
Started the Setup stage. First attempt with plain
`python3 -m venv .venv` failed: Python refuses to create a venv when the
absolute project path contains a PATH separator, and this repo lives in
"CIT 244: Python II". Fixed by creating the venv with `uv venv .venv`
(CPython 3.14.6), which handles the colon path. Installed flask 3.1.3,
pandas 3.1.0, numpy 2.5.4, pytest 9.2.0 (plus transitives: blinker, click,
iniconfig, itsdangerous, jinja2, markupsafe, packaging, pluggy, pygments,
python-dateutil, six, tzdata, werkzeug). Froze the environment into
requirements.txt (version bumped to 1.1) with a header note explaining the
uv workaround. Created the directory skeleton (data/, tests/, templates/,
static/js, static/css, static/vendor, docjar/notebin/wk9/imgbin) and vendored
Chart.js v4.6.1 to static/vendor/chart.umd.min.js (210KB, local, no CDN).
Updated README.md (version 1.1) so the Run block documents the uv commands
instead of the failing plain venv command. No commit yet, waiting on Jar
per the never-commit-unless-asked rule.

---------------------------------
