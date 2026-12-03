"""PNG export: the tier list replica rendered onto a QImage."""

from PySide6.QtGui import QColor, QImage, QPainter

from tierlist.services.export import ExportError, ExportRequest
from tierlist.ui.exports.painter import draw_tier_list, missing_font_notice

CARD_WIDTH = 200.0
CARD_HEIGHT = 260.0
MARGIN = 24.0
HEADER = 72.0


def export_png(request: ExportRequest) -> str | None:
    """Render the tier list to a single PNG image."""
    options = request.tier_list.options
    width = int(
        2 * MARGIN
        + options.columns * CARD_WIDTH
        + (options.columns - 1) * options.gap
    )
    height = int(
        2 * MARGIN
        + HEADER
        + options.rows * CARD_HEIGHT
        + (options.rows - 1) * options.gap
    )
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(QColor(options.background_color))
    painter = QPainter(image)
    try:
        draw_tier_list(
            painter, request, CARD_WIDTH, CARD_HEIGHT, MARGIN, HEADER
        )
    finally:
        painter.end()
    if not image.save(str(request.output_path), "PNG"):
        raise ExportError("The PNG file could not be written.")
    return missing_font_notice(request.settings.presentation_font)
