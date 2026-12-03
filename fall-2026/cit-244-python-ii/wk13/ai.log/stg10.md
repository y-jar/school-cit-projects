# Stage 10: deliverable polish and PDF

<!-- version: 0.1 -->

- Date: 2026-11-25
- Model: opencode-go/deepseek-v4-pro
- Purpose: Add boss-facing charts, tidy the write-up, and produce a clean
  PDF with the host pandoc and xelatex.
- Files allowed: `make_charts.py`, `tests/test_make_charts.py`,
  `docs/deliverables/park.jones.assetvaultwk13.md`,
  `docs/deliverables/pdf_style.tex`,
  `docs/deliverables/park.jones.assetvaultwk13.pdf`,
  `docs/deliverables/imgbin/`, `docs/deliverables/testfiles/`,
  `results.md`, `README.md`, `buildplan.md`, `ai.log/stg10.md`.
- Done when: the charts exist, the write-up is current, and the PDF builds
  with pandoc and xelatex.

## Prompt 1

```text
alright lets impliment the deliverables, lets improve from last assignment and add charts to indicate datapoints to the makebelieave Boss of this sinario. Bosses like simplicity and topdown views. also impliment more clean pdf. first adjust and cleanly format the first deliverable. sort data. then gather all data and impliment with charts, screenshots, and others for the pdf. attempt a plan incase i am missing anything. and check if we are missing any packages to convert to a pdf.
```

## AI Output

Checked the host for PDF tooling: pandoc, xelatex, pdflatex, LibreOffice,
chromium, and ImageMagick are all present, so no new packages are needed.
Found the write-up stale (v0.7 facts, 153 tests, six modules, no export or
auto-category mention). Asked four questions about chart data, popup
screenshots, the PDF tool, and the meaning of "sort data".

---------------------------------

## Prompt 2

```text
Both (Recommended) / Both before/after (Recommended) / Host pandoc (Recommended) / Write-up tidying (Recommended)
```

```text
go. im aware of GLM vision issues. deepseek will be used
```

## AI Output

Presented the v0.9 plan and, on approval, implemented it.

---------------------------------

## AI Output (implementation)

Wrote `make_charts.py` (version 0.9) that renders three boss-facing charts
from real data: `boss_dashboard.png` (type donut, warranty by year, data
completeness, headline numbers), `scale_composition.png` (the 5000-record
split), and `benchmark_takeaway.png` (sort time vs size, log scale). Added
`tests/test_make_charts.py` (3 smoke tests). Rewrote the write-up to v0.8
facts and 164 tests, added an executive-summary section and the before/after
popup screenshots, and sorted the mapping and appendix tables. Added
`pdf_style.tex` and generated the PDF with pandoc + xelatex. Copied the
charts into `testfiles/`. Ran the full suite: 164 passed. Logged real
output in `results.md`.

Command output (real):

```text
============================= 164 passed in 0.59s ==============================
```

```text
$ pandoc park.jones.assetvaultwk13.md -o park.jones.assetvaultwk13.pdf \
    --pdf-engine=xelatex -H pdf_style.tex --toc --toc-depth=2
(runs clean; writes a 2.7 MB PDF)
```

---------------------------------
