"""Presentation statistics about a tier list's media."""

from dataclasses import dataclass, field

from tierlist.models import TierList

PROVIDER_LABELS = {
    "cinemeta": "Movies",
    "tvmaze": "TV",
    "gamelegend": "Games",
    "internet_archive": "Archive",
    "musicbrainz": "Music",
    "manual": "Manual",
}


@dataclass
class TierListStats:
    """Aggregate facts about the cards and their media."""

    total_cells: int = 0
    filled: int = 0
    empty: int = 0
    with_description: int = 0
    by_provider: dict[str, int] = field(default_factory=dict)
    year_low: int | None = None
    year_high: int | None = None


def provider_label(provider: str) -> str:
    """Return the display label for a provider name."""
    return PROVIDER_LABELS.get(provider, provider.replace("_", " ").title())


def collect_stats(tier_list: TierList) -> TierListStats:
    """Aggregate card counts, per-source counts, and the year span."""
    filled_cards = [card for card in tier_list.cards if not card.is_empty()]
    by_provider: dict[str, int] = {}
    years: list[int] = []
    for card in filled_cards:
        if card.item is not None:
            label = provider_label(card.item.provider)
            by_provider[label] = by_provider.get(label, 0) + 1
        year = card.display_year
        if year is not None:
            years.append(year)
    return TierListStats(
        total_cells=len(tier_list.cards),
        filled=len(filled_cards),
        empty=len(tier_list.cards) - len(filled_cards),
        with_description=sum(
            1 for card in filled_cards if card.description.strip()
        ),
        by_provider=by_provider,
        year_low=min(years) if years else None,
        year_high=max(years) if years else None,
    )


def describe(stats: TierListStats) -> dict[str, str]:
    """Format the stats for display in exports."""
    sources = ", ".join(
        f"{label} {count}"
        for label, count in sorted(
            stats.by_provider.items(), key=lambda item: (-item[1], item[0])
        )
    )
    if stats.year_low is None or stats.year_high is None:
        years = "no years"
    elif stats.year_low == stats.year_high:
        years = str(stats.year_low)
    else:
        years = f"{stats.year_low} to {stats.year_high}"
    return {
        "filled": f"{stats.filled} of {stats.total_cells} cards filled",
        "sources": f"sources: {sources or 'none yet'}",
        "years": f"years: {years}",
        "notes": f"{stats.with_description} with notes",
    }
