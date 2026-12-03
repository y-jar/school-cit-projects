"""PDF export: a grid replica page plus listing pages, via QPdfWriter."""

from PySide6.QtCore import QMarginsF, QRectF
from PySide6.QtGui import (
    QColor,
    QPageLayout,
    QPageSize,
    QPainter,
    QPdfWriter,
)

from tierlist.services.export import ExportError, ExportRequest
from tierlist.services.stats import collect_stats, describe
from tierlist.ui.exports.painter import (
    draw_listing,
    draw_stats,
    draw_tier_list,
    missing_font_notice,
)

MARGIN = 16.0
TITLE_HEIGHT = 44.0
STATS_HEIGHT = 22.0
HEADER = TITLE_HEIGHT + STATS_HEIGHT


def export_pdf(request: ExportRequest) -> str | None:
    """Render the grid replica, then the full card listing, to PDF pages."""
    options = request.tier_list.options
    writer = QPdfWriter(str(request.output_path))
    writer.setResolution(96)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setPageOrientation(QPageLayout.Orientation.Landscape)
    writer.setPageMargins(
        QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter
    )
    page_width = writer.width()
    page_height = writer.height()
    page_rect = QRectF(0, 0, page_width, page_height)
    columns = options.columns
    rows = options.rows
    gap = options.gap
    card_width = (
        max(page_width - 2 * MARGIN - (columns - 1) * gap, columns) / columns
    )
    card_height = (
        max(page_height - 2 * MARGIN - HEADER - (rows - 1) * gap, rows) / rows
    )
    grid_width = columns * card_width + (columns - 1) * gap
    family = request.settings.presentation_font
    stats_display = describe(collect_stats(request.tier_list))
    painter = QPainter(writer)
    try:
        painter.fillRect(page_rect, QColor(options.background_color))
        draw_tier_list(
            painter,
            request,
            card_width,
            card_height,
            MARGIN,
            HEADER,
            TITLE_HEIGHT,
        )
        stats_rect = QRectF(
            MARGIN, MARGIN + TITLE_HEIGHT, grid_width, STATS_HEIGHT
        )
        draw_stats(painter, stats_rect, family, stats_display)
        if any(not card.is_empty() for card in request.tier_list.cards):
            writer.newPage()
            draw_listing(
                painter, request, page_rect, MARGIN, family, writer.newPage
            )
    finally:
        painter.end()
    if not request.output_path.is_file() or request.output_path.stat().st_size == 0:
        raise ExportError("The PDF file could not be written.")
    return missing_font_notice(request.settings.presentation_font)
