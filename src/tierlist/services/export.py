"""Export pipeline: format registry and shared steps. No Qt lives here."""

from dataclasses import dataclass, replace
from pathlib import Path

from tierlist.models import TierList
from tierlist.services.filenames import CollisionLimitReachedError, resolve_output_path
from tierlist.services.settings import Settings

Exporter = object
FORMAT_EXPORTERS: dict[str, object] = {}
FORMAT_SUFFIXES = {"html": "", "pdf": ".pdf", "png": ".png"}


class ExportError(Exception):
    """An export failure with a user-facing message."""

    def __init__(self, message: str) -> None:
        """Store the user-facing message."""
        super().__init__(message)
        self.message = message


@dataclass
class ExportRequest:
    """Everything an exporter needs to render one project."""

    tier_list: TierList
    settings: Settings
    image_paths: dict[int, str | None]
    attributions: dict[str, str]
    output_path: Path = Path("")


@dataclass
class ExportResult:
    """The outcome of an export attempt."""

    ok: bool
    message: str
    path: Path | None = None
    reveal_path: Path | None = None


def register_exporter(name: str, exporter: object) -> None:
    """Register an exporter callable under a format name."""
    FORMAT_EXPORTERS[name.lower()] = exporter


def available_formats() -> list[str]:
    """Return the sorted names of the registered export formats."""
    return sorted(FORMAT_EXPORTERS)


def output_directory(settings: Settings) -> Path:
    """Return the configured output directory or the documents default."""
    if settings.output_directory.strip():
        return Path(settings.output_directory.strip())
    documents = Path.home() / "Documents"
    return documents if documents.is_dir() else Path.home()


def format_suffix(format_name: str) -> str:
    """Return the file suffix a format writes, if any."""
    return FORMAT_SUFFIXES.get(format_name.lower(), "")


def preview_output_path(settings: Settings, format_name: str) -> str:
    """Return the next resolved output path for a format, as text."""
    try:
        path = resolve_output_path(
            settings.filename_template,
            output_directory(settings),
            suffix=format_suffix(format_name),
        )
    except CollisionLimitReachedError:
        return "No free name remains for this template."
    return str(path)


def export_project(request: ExportRequest, format_name: str) -> ExportResult:
    """Export the project in the chosen format using saved settings."""
    if not FORMAT_EXPORTERS:
        return ExportResult(False, "No export format is available.")
    name = format_name.lower()
    exporter = FORMAT_EXPORTERS.get(name)
    if exporter is None:
        return ExportResult(False, f"Unknown format: {format_name}.")
    suffix = format_suffix(name)
    output_dir = output_directory(request.settings)
    try:
        path = resolve_output_path(
            request.settings.filename_template, output_dir, suffix=suffix
        )
    except CollisionLimitReachedError:
        return ExportResult(False, "Too many exports already exist with this name.")
    prepared = replace(request, output_path=path)
    try:
        notice = exporter(prepared)
    except ExportError as error:
        return ExportResult(False, error.message)
    except OSError:
        return ExportResult(False, "The export could not be written.")
    message = f"Exported {path.name}."
    if notice:
        message = f"{message} ({notice})"
    if name == "html":
        reveal = path / "index.html"
    else:
        reveal = path.parent
    return ExportResult(True, message, path=path, reveal_path=reveal)


def _register_default_formats() -> None:
    """Register the built-in exporter. Imported late to avoid a cycle."""
    from tierlist.services.export_html import export_html

    register_exporter("html", export_html)


_register_default_formats()
