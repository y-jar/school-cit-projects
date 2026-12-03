"""PDF export: a single-page grid replica rendered through QPdfWriter."""

from PySide6.QtCore import QMarginsF, QRectF
from PySide6.QtGui import (
    QColor,
    QPageLayout,
    QPageSize,
    QPainter,
    QPdfWriter,
)

from tierlist.services.export import ExportError, ExportRequest
from tierlist.ui.exports.painter import draw_tier_list, missing_font_notice

MARGIN = 16.0
HEADER = 48.0


def export_pdf(request: ExportRequest) -> str | None:
    """Render the tier list to a single landscape PDF page."""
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
    columns = options.columns
    rows = options.rows
    gap = options.gap
    card_width = (
        max(page_width - 2 * MARGIN - (columns - 1) * gap, columns) / columns
    )
    card_height = (
        max(page_height - 2 * MARGIN - HEADER - (rows - 1) * gap, rows) / rows
    )
    painter = QPainter(writer)
    try:
        painter.fillRect(
            QRectF(0, 0, page_width, page_height),
            QColor(options.background_color),
        )
        draw_tier_list(
            painter, request, card_width, card_height, MARGIN, HEADER
        )
    finally:
        painter.end()
    if not request.output_path.is_file() or request.output_path.stat().st_size == 0:
        raise ExportError("The PDF file could not be written.")
    return missing_font_notice(request.settings.presentation_font)
