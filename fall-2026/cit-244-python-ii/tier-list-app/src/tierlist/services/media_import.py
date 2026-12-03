"""Manual import of local media files into the app assets directory."""

import hashlib
import shutil
from dataclasses import dataclass
from pathlib import Path

from tierlist.models import MediaItem

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_BYTES = 20 * 1024 * 1024


@dataclass
class ImportResult:
    """The outcome of a manual import attempt."""

    ok: bool
    message: str
    item: MediaItem | None = None


def import_media_file(path: Path, assets_dir: Path) -> ImportResult:
    """Validate a local file and copy it into the assets directory."""
    if not path.is_file():
        return ImportResult(False, f"No such file: {path.name}", None)
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return ImportResult(False, f"Unsupported file type: {path.name}", None)
    if path.stat().st_size > MAX_BYTES:
        return ImportResult(False, "The file is larger than 20 MB.", None)
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
    except OSError:
        return ImportResult(False, "The file could not be read.", None)
    prefix = digest.hexdigest()[:12]
    assets_dir.mkdir(parents=True, exist_ok=True)
    target = assets_dir / f"{prefix}{path.suffix.lower()}"
    try:
        shutil.copyfile(path, target)
    except OSError:
        return ImportResult(False, "The file could not be imported.", None)
    item = MediaItem(
        id=f"manual:{prefix}",
        provider="manual",
        title=path.stem,
        year=None,
        subtitle=None,
        image_url=str(target),
        page_url=None,
        media_type="image",
        raw=None,
    )
    return ImportResult(True, f"Imported {path.name}", item)
