# AI Conversation Log

This directory holds the prompt and response history for the project, one Markdown file per stage. The logs are an auditable deliverable and are exported to PDF for submission.

## Naming

- `<zero-padded index>-<kebab-case-stage>.md`, for example `01-docs-foundation.md` or `02-media-sidebar.md`.
- One file per stage. Do not merge stages.
- Append new turns to the current stage file. Never rewrite or reorder earlier entries.

## Format

```markdown
# Stage: <name>

## USER
Verbatim prompt.

## AI
Response summary or full text. Long tool output may be abbreviated with `[trimmed]`.
```

Rules:

- `## USER` and `## AI` headings, in chronological order.
- Quote user prompts verbatim, including typos, unless they contain secrets.
- AI text may be summarized for very long tool output, but never invented.
- Redact API keys, tokens, and personal paths before writing.
- Start the log as soon as a stage is approved and implementation begins.
- Finish a stage only after its log is current.

## Status

- Rule adopted during the submission deliverables stage.
- Logs present:
  - `01-docs-foundation.md`
  - `02-import-image.md`
  - `03-submission-deliverables.md`
  - `04-conversation-backfill.md`
  - `05-card-presentation.md`
  - `06-ribbon-and-html-theme.md`
  - `07-flaw-fixes.md`
  - `08-scaffold-and-grid.md`
  - `09-media-sidebar.md`
  - `10-musicbrainz-swap.md`
  - `11-keyless-pivot.md`
  - `12-drag-drop-swap.md`
  - `13-settings-and-persistence.md`
  - `14-export.md`
  - `15-card-rearrangement.md`
  - `16-export-completeness.md`
  - `17-quality-pass.md`
  - `18-submission-prep.md`
- Earlier session history is backfilled as of `04-conversation-backfill.md`.

## Export

- All stage files are combined into a single PDF for submission.
- PDF generation tooling is TBD.
- Redaction check is required before export.
