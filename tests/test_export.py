"""Tests for the export pipeline and format registry."""

from pathlib import Path

import tierlist.services.export as export_module
from tierlist.models import MediaItem, PresentationOptions, TierList
from tierlist.services.export import (
    ExportRequest,
    available_formats,
    export_project,
    format_suffix,
    output_directory,
    preview_output_path,
)
from tierlist.services.settings import Settings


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


def make_request(tmp_path: Path) -> ExportRequest:
    tier_list = TierList.create(PresentationOptions(columns=2, rows=1))
    tier_list.assign(0, make_item())
    return ExportRequest(
        tier_list=tier_list,
        settings=Settings(
            output_directory=str(tmp_path), filename_template="tierlist"
        ),
        image_paths={0: None},
        attributions={"cinemeta": "Movie metadata from Cinemeta."},
    )


def test_html_is_registered_by_default() -> None:
    assert "html" in available_formats()


def test_unknown_format_fails_with_message(tmp_path: Path) -> None:
    result = export_project(make_request(tmp_path), "docx")
    assert result.ok is False
    assert "Unknown format" in result.message


def test_empty_registry_reports_no_format(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr(export_module, "FORMAT_EXPORTERS", {})
    result = export_project(make_request(tmp_path), "html")
    assert result.ok is False
    assert "No export format" in result.message


def test_html_export_creates_a_bundle(tmp_path: Path) -> None:
    result = export_project(make_request(tmp_path), "html")
    assert result.ok is True
    assert result.path is not None
    assert result.path.is_dir()
    assert (result.path / "index.html").is_file()
    assert result.reveal_path == result.path / "index.html"


def test_html_failure_leaves_no_partial_bundle(
    tmp_path: Path, monkeypatch
) -> None:
    def explode(path: Path, text: str) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(
        "tierlist.services.export_html._write_text", explode
    )
    result = export_project(make_request(tmp_path), "html")
    assert result.ok is False
    assert not list(tmp_path.glob("*.partial"))
    assert not list(tmp_path.glob("tierlist*"))


def test_collision_cap_returns_message(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("tierlist.services.filenames.COLLISION_CAP", 0)
    (tmp_path / "tierlist").mkdir()
    result = export_project(make_request(tmp_path), "html")
    assert result.ok is False
    assert "Too many exports" in result.message


def test_format_suffixes() -> None:
    assert format_suffix("html") == ""
    assert format_suffix("pdf") == ".pdf"
    assert format_suffix("png") == ".png"


def test_preview_output_path_shows_resolved_name(tmp_path: Path) -> None:
    settings = Settings(
        output_directory=str(tmp_path), filename_template="list_{date}"
    )
    preview = preview_output_path(settings, "pdf")
    assert str(tmp_path) in preview
    assert "list_" in preview
    assert preview.endswith(".pdf")


def test_output_directory_defaults_to_documents(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert output_directory(Settings(output_directory="")) == tmp_path
    documents = tmp_path / "Documents"
    documents.mkdir()
    assert output_directory(Settings(output_directory="")) == documents
