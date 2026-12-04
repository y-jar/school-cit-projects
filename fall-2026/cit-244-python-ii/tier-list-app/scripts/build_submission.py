"""Build the M8 submission bundle.

Run inside nix-shell, offscreen:

    QT_QPA_PLATFORM=offscreen .venv/bin/python scripts/build_submission.py

Produces ``exports/submission/`` with the docs PDF, the AI conversation
log PDF, the preview HTML plus PDF, a sample export, screenshots, and a
source archive. Rerun after the final commit so the archive is current.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown as markdown_lib
from jinja2 import Environment, FileSystemLoader
from PySide6.QtCore import QMarginsF, QSizeF
from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtWidgets import QApplication

from tierlist.services.stats import TierListStats, describe

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION = ROOT / "exports" / "submission"
SCREENSHOTS_SRC = ROOT / "images-from-tests"
DOC_FILES = (
    "professor.md",
    "product-spec.md",
    "design.md",
    "architecture.md",
    "integrations.md",
    "roadmap.md",
    "manual-checklist.md",
)
SECRET_PATTERNS = re.compile(
    r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[\"'][a-z0-9_-]{8,}[\"']"
)


PDF_STYLE = (
    "body { font-family: sans-serif; }"
    "pre { font-family: monospace; white-space: pre-wrap; background: #eeeeee; }"
    "code { font-family: monospace; }"
    "table { border-collapse: collapse; }"
    "th, td { border: 1px solid #999999; padding: 4px 8px; }"
    "h1 { font-size: 20pt; }"
    "h2 { font-size: 16pt; }"
    "hr { border: none; border-top: 1px solid #999999; }"
)


def markdown_to_html(markdown: str) -> str:
    """Convert markdown to a styled HTML body."""
    body = markdown_lib.markdown(
        markdown, extensions=["extra", "sane_lists"]
    )
    return (
        f"<html><head><style>{PDF_STYLE}</style></head><body>{body}</body></html>"
    )


def md_to_pdf(markdown: str, path: Path) -> None:
    """Render markdown to a PDF through QTextDocument and QPdfWriter."""
    writer = QPdfWriter(str(path))
    writer.setResolution(96)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageMargins(
        QMarginsF(14, 14, 14, 14), QPageLayout.Unit.Millimeter
    )
    document = QTextDocument()
    document.setDefaultStyleSheet(PDF_STYLE)
    document.setHtml(markdown_to_html(markdown))
    document.setPageSize(QSizeF(writer.width(), writer.height()))
    document.print_(writer)


def build_docs_pdf() -> None:
    parts = [
        f"# {name}\n\n{(ROOT / 'docs' / name).read_text(encoding='utf-8')}"
        for name in DOC_FILES
    ]
    md_to_pdf("\n\n---\n\n".join(parts), SUBMISSION / "docs.pdf")


def build_aiconvo_pdf() -> None:
    stage_dir = ROOT / "docs" / "aiconvo"
    readme = (stage_dir / "README.md").read_text(encoding="utf-8")
    stages = sorted(
        path for path in stage_dir.glob("*.md") if path.name != "README.md"
    )
    parts = [
        f"# {path.stem}\n\n{path.read_text(encoding='utf-8')}" for path in stages
    ]
    md_to_pdf(
        "# AI conversation log\n\n" + readme + "\n\n---\n\n" + "\n\n---\n\n".join(parts),
        SUBMISSION / "aiconvo.pdf",
    )


def build_sample_export() -> dict:
    """Copy the committed sample export into the bundle and read its data."""
    source = ROOT / "sample-tierlist"
    target = SUBMISSION / "sample-tierlist"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)
    data = json.loads((source / "data.json").read_text(encoding="utf-8"))
    cards = data.get("cards", [])
    filled = [card for card in cards if not card.get("empty")]
    by_provider: dict[str, int] = {}
    years: list[int] = []
    with_description = 0
    for card in filled:
        label = card.get("provider_label") or "Unknown"
        by_provider[label] = by_provider.get(label, 0) + 1
        year = card.get("year")
        if isinstance(year, int):
            years.append(year)
        if str(card.get("description", "")).strip():
            with_description += 1
    stats = TierListStats(
        total_cells=len(cards),
        filled=len(filled),
        empty=len(cards) - len(filled),
        with_description=with_description,
        by_provider=by_provider,
        year_low=min(years) if years else None,
        year_high=max(years) if years else None,
    )
    rows = [
        {
            "number": card.get("index", 0) + 1,
            "title": card.get("title", ""),
            "year": card.get("year") if card.get("year") else "",
            "source": card.get("provider_label") or "",
            "description": card.get("description") or "",
        }
        for card in filled
    ]
    return {"stats": describe(stats), "cards": rows}


def count_tests() -> int:
    """Return the number of collected tests by asking pytest directly."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    match = re.search(r"(\d+) tests? collected", result.stdout + result.stderr)
    if match:
        return int(match.group(1))
    raise RuntimeError("could not determine test count")


def build_preview() -> None:
    sample = build_sample_export()
    screenshots_dir = SUBMISSION / "screenshots"
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    shots = []
    for source in sorted(SCREENSHOTS_SRC.glob("*.png")):
        target = screenshots_dir / source.name
        target.write_bytes(source.read_bytes())
        shots.append(target)
    python_files = len(list((ROOT / "src").rglob("*.py")))
    test_count = count_tests()
    environment = Environment(
        loader=FileSystemLoader(str(ROOT / "scripts")),
        autoescape=True,
    )
    template = environment.get_template("preview.html.j2")
    html = template.render(
        title="Tier List App",
        subtitle="CIT 244: Python II final project",
        overview=(
            "A local-first desktop tier list builder. Users search six keyless "
            "media sources, arrange cards by drag and drop, edit notes, and "
            "export the result as an offline HTML bundle, a PDF, or a PNG."
        ),
        python_files=python_files,
        test_count=test_count,
        screenshot_count=len(shots),
        sample_stats=sample["stats"],
        sample_cards=sample["cards"],
        screenshots=[{"name": shot.name, "stem": shot.stem} for shot in shots],
    )
    (SUBMISSION / "preview.html").write_text(html, encoding="utf-8")

    cards_md = "\n".join(
        f"| {c['number']} | {c['title']} | {c['year']} | {c['source']} | {c['description']} |"
        for c in sample["cards"]
    )
    summary = (
        "# Tier List App\n\nCIT 244: Python II final project.\n\n"
        f"{python_files} Python source files, {test_count} automated tests, "
        f"{len(shots)} screenshots. Six keyless media categories.\n\n"
        "## Sample export\n\n"
        f"{sample['stats']['filled']}. {sample['stats']['sources']}. "
        f"{sample['stats']['years']}. {sample['stats']['notes']}.\n\n"
        "| # | Title | Year | Source | Description |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"{cards_md}\n"
    )
    md_to_pdf(summary, SUBMISSION / "preview.pdf")


def build_source_archive() -> None:
    target = SUBMISSION / "project-files.tar.gz"
    subprocess.run(
        ["git", "archive", "--format=tar.gz", "--output", str(target), "HEAD"],
        cwd=str(ROOT),
        check=True,
    )


def scan_for_secrets() -> list[str]:
    findings: list[str] = []
    for path in list((ROOT / "src").rglob("*.py")) + list(
        (ROOT / "tests").rglob("*.py")
    ):
        text = path.read_text(encoding="utf-8")
        if SECRET_PATTERNS.search(text):
            findings.append(str(path.relative_to(ROOT)))
    return findings


def main() -> int:
    app = QApplication(sys.argv)
    SUBMISSION.mkdir(parents=True, exist_ok=True)
    build_docs_pdf()
    build_aiconvo_pdf()
    build_preview()
    build_source_archive()
    (SUBMISSION / "README.txt").write_text(
        "Submission bundle for the Tier List App, CIT 244: Python II.\n\n"
        "  docs.pdf             documentation set rendered to PDF\n"
        "  aiconvo.pdf          AI conversation log rendered to PDF\n"
        "  preview.html         preview page with screenshots and stats\n"
        "  preview.pdf          PDF mirror of the preview\n"
        "  sample-tierlist/     a sample HTML export\n"
        "  screenshots/         manual test screenshots\n"
        "  project-files.tar.gz source archive of the repository\n",
        encoding="utf-8",
    )
    findings = scan_for_secrets()
    print("Submission bundle:", SUBMISSION)
    for path in sorted(SUBMISSION.rglob("*")):
        if path.is_file():
            print(" ", path.relative_to(SUBMISSION), f"({path.stat().st_size} bytes)")
    if findings:
        print("WARNING: possible secrets in:", findings)
    else:
        print("No secrets found in source or tests.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
