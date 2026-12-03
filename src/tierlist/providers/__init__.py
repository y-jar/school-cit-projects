"""Provider package and the registry factory. Every provider is keyless."""

from tierlist.providers.base import MediaProvider
from tierlist.providers.cache import DiskCache
from tierlist.providers.cinemeta import CinemetaProvider
from tierlist.providers.gamelegend import GameLegendProvider
from tierlist.providers.internet_archive import InternetArchiveProvider
from tierlist.providers.musicbrainz import MusicBrainzProvider
from tierlist.providers.tvmaze import TvmazeProvider


def create_providers(cache: DiskCache) -> dict[str, MediaProvider]:
    """Build the provider registry. No credentials are read or required."""
    providers: list[MediaProvider] = [
        CinemetaProvider(cache=cache),
        TvmazeProvider(cache=cache),
        GameLegendProvider(cache=cache),
        InternetArchiveProvider(cache=cache),
        MusicBrainzProvider(cache=cache),
    ]
    return {provider.name: provider for provider in providers}
