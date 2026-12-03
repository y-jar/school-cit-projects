"""Shared painting of a tier list replica for PDF and PNG exports."""

from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPen, QPixmap

from tierlist.services.export import ExportRequest
from tierlist.ui import theme

IMAGE_RATIO = 0.62
TITLE_RATIO = 0.20
YEAR_RATIO = 0.10


def presentation_font(family: str, size: float) -> QFont:
    """Build the presentation font, falling back to the Qt default."""
    font = QFont(family) if family else QFont()
    font.setPointSizeF(max(size, 1.0))
    return font


def missing_font_notice(family: str) -> str | None:
    """Return a notice when the chosen family is not installed."""
    if not family:
        return None
    try:
        if family in QFontDatabase.families():
            return None
    except Exception:
        return None
    return f"font {family} is not installed, using the default"


def draw_tier_list(
    painter: QPainter,
    request: ExportRequest,
    card_width: float,
    card_height: float,
    margin: float,
    header_height: float,
) -> None:
    """Paint the tier list replica into an open painter."""
    options = request.tier_list.options
    gap = options.gap
    family = request.settings.presentation_font
    grid_width = options.columns * card_width + (options.columns - 1) * gap

    painter.setFont(presentation_font(family, header_height * 0.5))
    painter.setPen(QColor(theme.TEXT))
    title_rect = QRectF(margin, margin, grid_width, header_height)
    painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, options.title)

    for card in request.tier_list.cards:
        column = card.index % options.columns
        row = card.index // options.columns
        x = margin + column * (card_width + gap)
        y = margin + header_height + row * (card_height + gap)
        rect = QRectF(x, y, card_width, card_height)
        painter.fillRect(rect, QColor(theme.SURFACE))
        painter.setPen(QPen(QColor(theme.BORDER), 1))
        painter.drawRect(QRectF(x + 0.5, y + 0.5, card_width - 1, card_height - 1))

        if card.is_empty():
            painter.setFont(presentation_font(family, card_height * 0.14))
            painter.setPen(QColor(theme.FAINT))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "+")
            continue

        image_height = card_height * IMAGE_RATIO
        image_rect = QRectF(x + 1, y + 1, card_width - 2, image_height)
        source = request.image_paths.get(card.index)
        if source is not None and Path(source).is_file():
            _draw_image(painter, source, image_rect)
        else:
            painter.fillRect(image_rect, QColor(theme.SURFACE_HOVER))
            painter.setFont(presentation_font(family, image_height * 0.3))
            painter.setPen(QColor(theme.ACCENT))
            title = card.display_title
            painter.drawText(
                image_rect, Qt.AlignmentFlag.AlignCenter, title[:1].upper() or "?"
            )

        if options.show_titles:
            title_rect = QRectF(
                x + 8,
                y + image_height + 4,
                card_width - 16,
                card_height * TITLE_RATIO,
            )
            painter.setFont(presentation_font(family, card_height * 0.08))
            painter.setPen(QColor(theme.TEXT))
            painter.drawText(
                title_rect,
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                card.display_title,
            )

        year = card.display_year
        if year is not None:
            year_rect = QRectF(
                x + 8,
                y + image_height + card_height * TITLE_RATIO,
                card_width - 16,
                card_height * YEAR_RATIO,
            )
            painter.setFont(presentation_font(family, card_height * 0.07))
            painter.setPen(QColor(theme.MUTED))
            painter.drawText(
                year_rect,
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                str(year),
            )

        if options.show_numbers:
            badge = QRectF(x + 4, y + 4, card_width * 0.25, card_height * 0.1)
            painter.setFont(presentation_font(family, card_height * 0.07))
            painter.setPen(QColor(theme.ACCENT))
            painter.drawText(badge, Qt.AlignmentFlag.AlignLeft, str(card.index + 1))


def _draw_image(painter: QPainter, source: str, rect: QRectF) -> None:
    """Draw a local image file into the rect, center-cropped."""
    pixmap = QPixmap(source)
    if pixmap.isNull():
        painter.fillRect(rect, QColor(theme.SURFACE_HOVER))
        return
    scaled = pixmap.scaled(
        int(rect.width()),
        int(rect.height()),
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    overflow_x = max(0, (scaled.width() - int(rect.width())) // 2)
    overflow_y = max(0, (scaled.height() - int(rect.height())) // 2)
    source_rect = scaled.copy(
        overflow_x,
        overflow_y,
        int(rect.width()),
        int(rect.height()),
    )
    painter.drawPixmap(rect.toRect(), source_rect)
