"""Project data model: cards, presentation options, and the tier list."""

from dataclasses import dataclass, field

from tierlist.models.media import MediaItem

SCHEMA_VERSION = 1
MIN_COLUMNS = 1
MAX_COLUMNS = 12
MIN_ROWS = 1
MAX_ROWS = 12
MIN_GAP = 0
MAX_GAP = 64
UNTITLED = "Untitled"


def clamp_int(value: int, minimum: int, maximum: int) -> int:
    """Clamp an integer into an inclusive range."""
    return max(minimum, min(maximum, value))


@dataclass
class Card:
    """One grid cell that optionally holds media plus notes and overrides."""

    index: int
    item: MediaItem | None
    description: str = ""
    title_override: str | None = None
    year_override: int | None = None

    @property
    def display_title(self) -> str:
        """Return the title override, then the metadata title, then a placeholder."""
        if self.title_override:
            return self.title_override
        if self.item is not None and self.item.title:
            return self.item.title
        return UNTITLED

    @property
    def display_year(self) -> int | None:
        """Return the year override when set, otherwise the metadata year."""
        if self.year_override is not None:
            return self.year_override
        if self.item is not None:
            return self.item.year
        return None

    def is_empty(self) -> bool:
        """Report whether the card holds no media."""
        return self.item is None

    def clear(self) -> None:
        """Remove the media item, the description, and the overrides."""
        self.item = None
        self.description = ""
        self.title_override = None
        self.year_override = None


@dataclass
class PresentationOptions:
    """Presentation settings saved with the project and applied to exports."""

    title: str = "Tier List"
    show_titles: bool = True
    columns: int = 5
    rows: int = 5
    background_type: str = "color"
    background_color: str = "#1a1a1a"
    gap: int = 20
    show_numbers: bool = False

    def __post_init__(self) -> None:
        self.clamp()

    def clamp(self) -> None:
        """Clamp the numeric values into their supported ranges."""
        self.columns = clamp_int(self.columns, MIN_COLUMNS, MAX_COLUMNS)
        self.rows = clamp_int(self.rows, MIN_ROWS, MAX_ROWS)
        self.gap = clamp_int(self.gap, MIN_GAP, MAX_GAP)


@dataclass
class TierList:
    """The card grid plus the presentation options saved with a project."""

    cards: list[Card] = field(default_factory=list)
    options: PresentationOptions = field(default_factory=PresentationOptions)
    name: str = "Untitled"
    schema_version: int = SCHEMA_VERSION

    @classmethod
    def create(cls, options: PresentationOptions | None = None) -> "TierList":
        """Create a tier list with empty cards sized to the options."""
        opts = options if options is not None else PresentationOptions()
        cards = [Card(index=i, item=None) for i in range(opts.columns * opts.rows)]
        return cls(cards=cards, options=opts)

    def card_at(self, index: int) -> Card | None:
        """Return the card at an index, or None when out of range."""
        if 0 <= index < len(self.cards):
            return self.cards[index]
        return None

    def first_empty_index(self) -> int | None:
        """Return the index of the first empty card, or None when the grid is full."""
        for card in self.cards:
            if card.is_empty():
                return card.index
        return None

    def assign(self, index: int, item: MediaItem) -> None:
        """Place media on a card, discarding any previous notes and overrides."""
        self.assign_content(index, item)

    def assign_content(
        self,
        index: int,
        item: MediaItem,
        description: str = "",
        title_override: str | None = None,
        year_override: int | None = None,
    ) -> None:
        """Place media on a card with explicit notes and overrides."""
        card = self.card_at(index)
        if card is None:
            return
        card.item = item
        card.description = description
        card.title_override = title_override
        card.year_override = year_override

    def clear(self, index: int) -> None:
        """Empty a card back to its ``+`` placeholder state."""
        card = self.card_at(index)
        if card is not None:
            card.clear()

    def swap(self, first: int, second: int) -> None:
        """Exchange the full content of two cards so notes stay attached."""
        left = self.card_at(first)
        right = self.card_at(second)
        if left is None or right is None:
            return
        left.item, right.item = right.item, left.item
        left.description, right.description = right.description, left.description
        left.title_override, right.title_override = (
            right.title_override,
            left.title_override,
        )
        left.year_override, right.year_override = (
            right.year_override,
            left.year_override,
        )

    def move(self, source_index: int, target_index: int) -> None:
        """Move a filled card's content to an empty card, clearing the source."""
        source = self.card_at(source_index)
        target = self.card_at(target_index)
        if source is None or target is None:
            return
        if source.is_empty() or not target.is_empty():
            return
        target.item = source.item
        target.description = source.description
        target.title_override = source.title_override
        target.year_override = source.year_override
        source.clear()

    def resize(self, columns: int, rows: int) -> None:
        """Set the grid size; cards beyond the new bounds are dropped."""
        self.options.columns = columns
        self.options.rows = rows
        self.options.clamp()
        self._sync_cards()

    def _sync_cards(self) -> None:
        """Grow or trim the card list to match the option grid size."""
        target = self.options.columns * self.options.rows
        if len(self.cards) < target:
            start = len(self.cards)
            self.cards.extend(Card(index=i, item=None) for i in range(start, target))
        elif len(self.cards) > target:
            del self.cards[target:]
        for position, card in enumerate(self.cards):
            card.index = position
