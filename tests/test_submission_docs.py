"""Tests for the markdown to PDF path used by the submission build."""

from pathlib import Path

from scripts.build_submission import markdown_to_html, md_to_pdf


def test_markdown_to_html_preserves_tables_code_and_headings() -> None:
    markdown = (
        "# Heading\n\n"
        "Some **bold** and `inline code`.\n\n"
        "| A | B |\n|---|---|\n| 1 | 2 |\n\n"
        "```python\nprint('hi')\n```\n"
    )
    html = markdown_to_html(markdown)
    assert "<h1>Heading</h1>" in html
    assert "<strong>bold</strong>" in html
    assert "<code>inline code</code>" in html
    assert "<table>" in html
    assert "language-python" in html


def test_md_to_pdf_renders_multiple_pages(qapp, tmp_path: Path) -> None:
    markdown = "\n\n".join(
        f"## Section {index}\n\nParagraph text for section {index}.\n"
        for index in range(80)
    )
    path = tmp_path / "out.pdf"
    md_to_pdf(markdown, path)
    data = path.read_bytes()
    assert data[:5] == b"%PDF-"
    pages = data.count(b"/Type /Page") - data.count(b"/Type /Pages")
    assert pages > 3
