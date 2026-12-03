"""PNG export: the tier list replica with a statistics line, on a QImage."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QImage, QPainter

from tierlist.services.export import ExportError, ExportRequest
from tierlist.services.stats import collect_stats, describe
from tierlist.ui.exports.painter import (
    draw_stats,
    draw_tier_list,
    missing_font_notice,
)

CARD_WIDTH = 200.0
CARD_HEIGHT = 260.0
MARGIN = 24.0
TITLE_HEIGHT = 46.0
STATS_HEIGHT = 26.0
HEADER = TITLE_HEIGHT + STATS_HEIGHT


def export_png(request: ExportRequest) -> str | None:
    """Render the tier list replica to a single PNG image."""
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
    grid_width = options.columns * CARD_WIDTH + (options.columns - 1) * options.gap
    stats_display = describe(collect_stats(request.tier_list))
    painter = QPainter(image)
    try:
        draw_tier_list(
            painter,
            request,
            CARD_WIDTH,
            CARD_HEIGHT,
            MARGIN,
            HEADER,
            TITLE_HEIGHT,
        )
        stats_rect = QRectF(
            MARGIN, MARGIN + TITLE_HEIGHT, grid_width, STATS_HEIGHT
        )
        draw_stats(
            painter,
            stats_rect,
            request.settings.presentation_font,
            stats_display,
        )
    finally:
        painter.end()
    if not image.save(str(request.output_path), "PNG"):
        raise ExportError("The PNG file could not be written.")
    return missing_font_notice(request.settings.presentation_font)
