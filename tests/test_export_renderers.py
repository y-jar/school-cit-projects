"""Tests for the Qt PDF and PNG export renderers."""

from pathlib import Path

from PySide6.QtGui import QImage

import tierlist.services.export as export_module
from tierlist.models import MediaItem, PresentationOptions, TierList
from tierlist.services.export import ExportRequest
from tierlist.services.settings import Settings
from tierlist.ui.exports import export_pdf, export_png


def make_item(**overrides) -> MediaItem:
    fields: dict = {
        "id": "cinemeta:tt0133093",
        "provider": "cinemeta",
        "title": "The Matrix",
        "year": 1999,
        "subtitle": None,
        "image_url": None,
        "page_url": None,
        "media_type": "movie",
        "raw": None,
    }
    fields.update(overrides)
    return MediaItem(**fields)


def make_render_request(
    output: Path, tmp_path: Path, font: str = ""
) -> ExportRequest:
    tier_list = TierList.create(PresentationOptions(columns=2, rows=1, title="My List"))
    tier_list.assign(0, make_item())
    tier_list.cards[0].description = "note"
    return ExportRequest(
        tier_list=tier_list,
        settings=Settings(
            output_directory=str(tmp_path),
            filename_template="tierlist",
            presentation_font=font,
        ),
        image_paths={0: None, 1: None},
        attributions={"cinemeta": "Movie metadata from Cinemeta."},
        output_path=output,
    )


def test_pdf_has_magic_bytes(qapp, tmp_path: Path) -> None:
    path = tmp_path / "out.pdf"
    notice = export_pdf(make_render_request(path, tmp_path))
    assert path.is_file()
    assert path.read_bytes()[:5] == b"%PDF-"
    assert notice is None


def test_png_decodes(qapp, tmp_path: Path) -> None:
    path = tmp_path / "out.png"
    export_png(make_render_request(path, tmp_path))
    image = QImage(str(path))
    assert not image.isNull()
    assert image.width() > 0
    assert image.height() > 0


def test_missing_font_yields_notice(qapp, tmp_path: Path) -> None:
    path = tmp_path / "notice.pdf"
    notice = export_pdf(
        make_render_request(path, tmp_path, font="Definitely Missing Family XYZ")
    )
    assert notice is not None
    assert "not installed" in notice


def test_format_registration(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setitem(
        export_module.FORMAT_EXPORTERS, "doc", lambda request: None
    )
    assert "doc" in export_module.available_formats()
