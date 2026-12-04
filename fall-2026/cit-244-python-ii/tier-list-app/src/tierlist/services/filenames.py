"""Export filename templates: token expansion, collisions, and previews."""

from datetime import datetime
from pathlib import Path

DEFAULT_TEMPLATE = "tierlist"
DATE_TOKEN = "{date}"
TIME_TOKEN = "{time}"
SPACER_TOKEN = "{spacer}"
COLLISION_CAP = 100


class CollisionLimitReachedError(Exception):
    """Raised when no free name remains under the collision cap."""

    def __init__(self, base: str) -> None:
        """Store the base name that ran out of suffixes."""
        super().__init__(
            f"No free name found for {base} after {COLLISION_CAP} attempts."
        )
        self.base = base


def expand_template(template: str, when: datetime | None = None) -> str:
    """Expand the date, time, and spacer tokens; unknown tokens stay."""
    moment = when or datetime.now()
    resolved = template.strip() or DEFAULT_TEMPLATE
    resolved = resolved.replace(SPACER_TOKEN, "_")
    resolved = resolved.replace(DATE_TOKEN, moment.strftime("%Y-%m-%d"))
    resolved = resolved.replace(TIME_TOKEN, moment.strftime("%H%M%S"))
    return resolved


def resolve_output_path(
    template: str,
    output_dir: Path,
    when: datetime | None = None,
    suffix: str = "",
) -> Path:
    """Return the first free output path for the template in the directory."""
    base = expand_template(template, when)
    candidate = output_dir / f"{base}{suffix}"
    if not candidate.exists():
        return candidate
    for counter in range(1, COLLISION_CAP + 1):
        candidate = output_dir / f"{base}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
    raise CollisionLimitReachedError(base)


def preview_names(
    template: str, count: int = 3, when: datetime | None = None
) -> list[str]:
    """Return the first resolved names the template would produce."""
    base = expand_template(template, when)
    names = [base]
    for counter in range(1, count):
        names.append(f"{base}_{counter}")
    return names
