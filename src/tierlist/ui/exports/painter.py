"""Shared painting of a tier list replica for PDF and PNG exports."""

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter, QPen, QPixmap

from tierlist.services.export import ExportRequest
from tierlist.services.stats import collect_stats, describe, provider_label
from tierlist.ui import theme

IMAGE_RATIO = 0.62
TITLE_RATIO = 0.20
YEAR_RATIO = 0.10
STATS_KEYS = ("filled", "sources", "years", "notes")
LISTING_HEADINGS = ("#", "Title", "Year", "Source", "Description")
LISTING_FRACTIONS = (0.04, 0.26, 0.06, 0.12, 0.52)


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
    title_height: float,
) -> None:
    """Paint the tier list replica into an open painter."""
    options = request.tier_list.options
    gap = options.gap
    family = request.settings.presentation_font
    grid_width = options.columns * card_width + (options.columns - 1) * gap

    painter.setFont(presentation_font(family, title_height * 0.42))
    painter.setPen(QColor(theme.TEXT))
    title_rect = QRectF(margin, margin, grid_width, title_height)
    title_metrics = painter.fontMetrics()
    list_title = title_metrics.elidedText(
        options.title, Qt.TextElideMode.ElideRight, int(title_rect.width())
    )
    painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, list_title)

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

        has_note = bool(card.description.strip())
        image_ratio = 0.44 if has_note else IMAGE_RATIO
        image_height = card_height * image_ratio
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
            title_metrics = painter.fontMetrics()
            title_lines = fit_text(
                title_metrics,
                card.display_title,
                int(title_rect.width()),
                max(1, int(title_rect.height() / title_metrics.height())),
            )
            line_y = title_rect.y()
            for line in title_lines:
                painter.drawText(
                    QRectF(
                        title_rect.x(),
                        line_y,
                        title_rect.width(),
                        title_metrics.height(),
                    ),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                    line,
                )
                line_y += title_metrics.height()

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

        if has_note:
            note_top = y + image_height + card_height * (TITLE_RATIO + YEAR_RATIO) + 4
            note_rect = QRectF(
                x + 8,
                note_top,
                card_width - 16,
                card_height - (note_top - y) - 8,
            )
            painter.setFont(presentation_font(family, card_height * 0.06))
            painter.setPen(QColor(theme.MUTED))
            note_metrics = painter.fontMetrics()
            note_lines = fit_text(
                note_metrics,
                card.description,
                int(note_rect.width()),
                max(1, int(note_rect.height() / note_metrics.height())),
            )
            note_y = note_rect.y()
            for line in note_lines:
                painter.drawText(
                    QRectF(
                        note_rect.x(),
                        note_y,
                        note_rect.width(),
                        note_metrics.height(),
                    ),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                    line,
                )
                note_y += note_metrics.height()

        if options.show_numbers:
            badge = QRectF(x + 4, y + 4, card_width * 0.25, card_height * 0.1)
            painter.setFont(presentation_font(family, card_height * 0.07))
            painter.setPen(QColor(theme.ACCENT))
            painter.drawText(badge, Qt.AlignmentFlag.AlignLeft, str(card.index + 1))


def draw_stats(
    painter: QPainter, rect: QRectF, family: str, stats_display: dict[str, str]
) -> None:
    """Draw the one-line statistics summary centered in the rect."""
    text = " · ".join(stats_display[key] for key in STATS_KEYS)
    painter.setFont(presentation_font(family, rect.height() * 0.5))
    metrics = painter.fontMetrics()
    text = metrics.elidedText(
        text, Qt.TextElideMode.ElideRight, int(rect.width())
    )
    painter.setPen(QColor(theme.MUTED))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


def wrap_text(metrics, text: str, width: int) -> list[str]:
    """Word-wrap text to a pixel width."""
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if not current or metrics.horizontalAdvance(candidate) <= width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def fit_text(metrics, text: str, width: int, max_lines: int) -> list[str]:
    """Wrap text, capped at max_lines with the remainder elided."""
    lines = wrap_text(metrics, text, width)
    if len(lines) <= max_lines:
        return lines
    remainder = " ".join(lines[max_lines - 1 :])
    kept = lines[: max_lines - 1]
    kept.append(
        metrics.elidedText(remainder, Qt.TextElideMode.ElideRight, width)
    )
    return kept


def draw_listing(
    painter: QPainter,
    request: ExportRequest,
    page_rect: QRectF,
    margin: float,
    family: str,
    turn_page: Callable[[], bool],
) -> None:
    """Draw the full card listing, turning pages as needed."""
    filled = [card for card in request.tier_list.cards if not card.is_empty()]
    if not filled:
        return
    usable = page_rect.width() - 2 * margin
    widths = [usable * fraction for fraction in LISTING_FRACTIONS]
    body_font = presentation_font(family, 9)
    head_font = presentation_font(family, 10)
    metrics = painter.fontMetrics()
    body_line = metrics.height() + 2
    max_lines = max(1, int((page_rect.height() - 2 * margin - 34) / body_line))

    def draw_heading(y: float) -> float:
        painter.setFont(head_font)
        painter.setPen(QColor(theme.MUTED))
        x = margin
        for heading, width in zip(LISTING_HEADINGS, widths):
            painter.drawText(
                QRectF(x, y, width, 22), Qt.AlignmentFlag.AlignLeft, heading
            )
            x += width
        return y + 30

    y = draw_heading(margin)
    painter.setFont(body_font)
    metrics = painter.fontMetrics()
    for card in filled:
        item = card.item
        year = card.display_year
        cells = (
            str(card.index + 1),
            card.display_title,
            str(year) if year is not None else "",
            provider_label(item.provider) if item is not None else "",
            card.description,
        )
        wrapped = [
            wrap_text(metrics, value, int(width))[:max_lines]
            for value, width in zip(cells, widths)
        ]
        row_lines = max(len(lines) for lines in wrapped)
        row_height = row_lines * body_line + 8
        if y + row_height > page_rect.height() - margin:
            turn_page()
            y = draw_heading(margin)
            painter.setFont(body_font)
        painter.setPen(QColor(theme.TEXT))
        x = margin
        for lines, width in zip(wrapped, widths):
            for offset, line in enumerate(lines):
                cell = QRectF(x, y + offset * body_line, width, body_line)
                painter.drawText(
                    cell,
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                    line,
                )
            x += width
        y += row_height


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
