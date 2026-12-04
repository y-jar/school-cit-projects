# Tier List App

A desktop tier-list builder: drag media onto a grid of tier cards, rank them, add reasons, and export the result as HTML, PDF, or PNG.

Built as the final project for CIT 244: Python II.

## Status

Scaffold, core grid, media sidebar, drag and drop, export, and the quality pass are complete (M1 through M7): tested models, the card grid with instant expansion and editing, fully keyless provider search across all six categories (no accounts, logins, or API keys anywhere), Import image, presentation options, a settings dialog with filename templates, versioned project save/load, HTML, PDF, and PNG exports that list every card with its description and present media statistics, keyboard accessibility, and locked theme tokens. Submission prep (M8) is done: the docs PDF, the AI conversation log PDF, and the preview HTML plus PDF all build from one script. Submission is in the December 7 to 10 window.

## Features

- Tier grid with `+` placeholder cards for empty slots.
- Collapsed cards show media, title, and year. Single click expands to show the description, double click edits it.
- Add cards manually or pick media from repository search.
- Drag media onto a card: empty cards accept it, filled cards swap.
- Cancel a drag with `Esc`, or remove a card with a delete widget.
- Side panel with an **Add items** / **Options** ribbon, plus Export and Settings actions.
- Add items: category tabs (Movies, TV, Games, Books, Music, Archive, Custom), search, results, and **Import image**.
- Options: title, show titles, width/height, background, gap, and show numbers, saved per project.
- Settings for output directory, file format template, presentation font, and save behavior.
- Export to HTML, PDF, and PNG, using the selected presentation font.
- HTML export creates a self-contained folder with the grid page, per-card pages, media, CSS, and amber particle background.

## Tech stack

- Python 3.11+ with PySide6 for the desktop GUI.
- Media metadata and images from keyless external APIs, no signups or keys:
  - Cinemeta (the public Stremio metadata add-on) for movies.
  - [TVmaze](https://www.tvmaze.com/api) for TV.
  - [GameLegend](https://www.gamelegend.com/docs/api) for games.
  - [Internet Archive](https://archive.org/) for books and archive media.
  - [MusicBrainz](https://musicbrainz.org/) for music, with cover art from the [Cover Art Archive](https://coverartarchive.org/).

## Documentation

- [Product spec](docs/product-spec.md): goals, features, acceptance criteria, client requirements.
- [API integrations](docs/integrations.md): providers, categories, auth, caching, attribution.
- [Design](docs/design.md): UI breakdown from the brainstorm sketches.
- [Architecture](docs/architecture.md): modules, data model, export pipeline.
- [Roadmap](docs/roadmap.md): milestones and delivery timeline.
- [Docs index](docs/index.md): everything above in one place.
- [AI conversation log](docs/aiconvo/README.md): per-stage prompt history for the submission PDF.
- [Client brief](docs/professor.md): the professor's assignment prompt and constraints.
- [Brainstorm](docs/brainstorm/basicthoughts): raw feature notes and Excalidraw exports.

## Submission deliverables

- Project files: source, tests, and docs.
- AI conversation log as PDF, generated from `docs/aiconvo/`.
- HTML preview page of screenshots, data, and stats.
- PDF version of the preview page.
- Documentation PDF.

## Quickstart

Requires Nix (nixpkgs) and `uv`. The Nix shell supplies the native Qt runtime libraries that pip-installed PySide6 needs on NixOS.

```console
nix-shell                       # enter the dev shell
uv venv                         # create .venv, first time only
uv pip install -e ".[dev]"      # install pinned dependencies
.venv/bin/python -m pytest      # run the test suite
.venv/bin/python -m tierlist    # launch the app
```

Or run `./run.sh` for a one-command launch. Note: `uv run` does not work in this checkout because the directory name contains a colon. Call `.venv/bin/python` directly.

## Submission

Build the M8 submission bundle into `exports/submission/` (git-ignored):

```console
QT_QPA_PLATFORM=offscreen .venv/bin/python scripts/build_submission.py
```

It produces the docs PDF, the AI conversation log PDF, the preview HTML plus PDF, a sample export, screenshots, and a source archive. Rerun it after the final commit so the archive is current.

## Repository rules

See [AGENTS.md](AGENTS.md) for structure, formatting, and contribution conventions.
