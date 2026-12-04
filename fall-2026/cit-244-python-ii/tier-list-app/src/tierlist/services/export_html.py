"""HTML export: a self-contained directory bundle that works offline."""

import hashlib
import json
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from tierlist.models import Card
from tierlist.services.export import ExportError, ExportRequest
from tierlist.services.stats import collect_stats, describe, provider_label

TEMPLATE_DIR = Path(__file__).parent.parent / "resources" / "html"
STYLE_SOURCE = TEMPLATE_DIR / "style.css"
PARTICLES_SOURCE = TEMPLATE_DIR / "particles.js"
MEDIA_DIR = "assets/media"
FONT_FALLBACK_STACK = "'Segoe UI', system-ui, sans-serif"

_ENV = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "j2"]),
)


def export_html(request: ExportRequest) -> str | None:
    """Write the bundle: index, per-card pages, data.json, and assets.

    The bundle is staged under a ``.partial`` sibling and renamed into
    place at the end, so a failure never leaves a half-written bundle.
    """
    bundle = request.output_path
    staging = bundle.with_name(bundle.name + ".partial")
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    try:
        _build_bundle(request, staging)
        staging.rename(bundle)
    except ExportError:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    except OSError as error:
        shutil.rmtree(staging, ignore_errors=True)
        raise ExportError("The export folder could not be created.") from error
    return None


def _build_bundle(request: ExportRequest, staging: Path) -> None:
    """Build the whole bundle into the staging directory."""
    media_dir = staging / MEDIA_DIR
    cards_dir = staging / "cards"
    assets_dir = staging / "assets"
    try:
        media_dir.mkdir(parents=True, exist_ok=True)
        cards_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(STYLE_SOURCE, assets_dir / "style.css")
        shutil.copyfile(PARTICLES_SOURCE, assets_dir / "particles.js")
    except OSError as error:
        raise ExportError("The export folder could not be created.") from error

    image_map = _copy_images(request, media_dir)
    cards = [_card_view(card, image_map) for card in request.tier_list.cards]
    _write_index(request, cards, staging)
    for card, view in zip(request.tier_list.cards, cards):
        if not view["empty"]:
            _write_card_page(request, view, cards_dir)
    _write_data(request, cards, image_map, staging)


def _source_key(image_url: str | None) -> str:
    """Return a stable, non-identifying key for an image source."""
    if not image_url:
        return ""
    if image_url.startswith(("http://", "https://")):
        return image_url
    return Path(image_url).name


def _copy_images(request: ExportRequest, media_dir: Path) -> dict[str, str]:
    """Copy card images into the bundle, keyed by a sanitized source."""
    image_map: dict[str, str] = {}
    for card in request.tier_list.cards:
        if card.item is None or not card.item.image_url:
            continue
        source = request.image_paths.get(card.index)
        url = card.item.image_url
        key = _source_key(url)
        if key in image_map or source is None or not Path(source).is_file():
            continue
        extension = Path(source).suffix.lower() or ".jpg"
        name = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12] + extension
        try:
            shutil.copyfile(source, media_dir / name)
        except OSError as error:
            raise ExportError("A card image could not be copied.") from error
        image_map[key] = f"{MEDIA_DIR}/{name}"
    return image_map


def _card_view(card: Card, image_map: dict[str, str]) -> dict:
    item = card.item
    image = image_map.get(_source_key(item.image_url)) if item is not None else None
    title = card.display_title
    return {
        "index": card.index,
        "empty": card.is_empty(),
        "title": title,
        "year": card.display_year,
        "description": card.description,
        "image": image,
        "initial": title[:1].upper() if title else "?",
        "page_url": item.page_url if item is not None else None,
        "provider_label": provider_label(item.provider) if item is not None else None,
    }


def _attributions(request: ExportRequest) -> list[str]:
    used = {
        card.item.provider
        for card in request.tier_list.cards
        if card.item is not None
    }
    return [
        request.attributions[name]
        for name in sorted(used)
        if name in request.attributions
    ]


def _write_index(
    request: ExportRequest, cards: list[dict], bundle: Path
) -> None:
    options = request.tier_list.options
    template = _ENV.get_template("index.html.j2")
    stats_display = describe(collect_stats(request.tier_list))
    html = template.render(
        title=options.title,
        background_color=options.background_color,
        font_stack=_font_stack(request.settings.presentation_font),
        columns=options.columns,
        gap=options.gap,
        show_titles=options.show_titles,
        show_numbers=options.show_numbers,
        cards=cards,
        stats=stats_display,
        attributions=_attributions(request),
    )
    _write_text(bundle / "index.html", html)


def _write_card_page(
    request: ExportRequest, view: dict, cards_dir: Path
) -> None:
    options = request.tier_list.options
    template = _ENV.get_template("card.html.j2")
    html = template.render(
        title=options.title,
        background_color=options.background_color,
        font_stack=_font_stack(request.settings.presentation_font),
        card=view,
        attributions=_attributions(request),
    )
    _write_text(cards_dir / f"card-{view['index']}.html", html)


def _write_data(
    request: ExportRequest,
    cards: list[dict],
    image_map: dict[str, str],
    bundle: Path,
) -> None:
    options = request.tier_list.options
    payload = {
        "title": options.title,
        "options": {
            "columns": options.columns,
            "rows": options.rows,
            "gap": options.gap,
            "background_color": options.background_color,
            "show_titles": options.show_titles,
            "show_numbers": options.show_numbers,
        },
        "cards": cards,
        "images": image_map,
    }
    _write_text(bundle / "data.json", json.dumps(payload, indent=2))


def _font_stack(family: str) -> str:
    if family:
        return f"'{family}', {FONT_FALLBACK_STACK}"
    return FONT_FALLBACK_STACK


def _write_text(path: Path, text: str) -> None:
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as error:
        raise ExportError("The bundle files could not be written.") from error
