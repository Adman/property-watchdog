"""Property listing parsers for different portals."""

from property_watchdog.parsers.base import BaseParser
from property_watchdog.parsers.nehnutelnosti_sk import NehnutelnostiSkParser

PARSERS: dict[str, type[BaseParser]] = {
    "nehnutelnosti.sk": NehnutelnostiSkParser,
}


def get_parser_for_url(url: str) -> BaseParser | None:
    """Return a parser instance for the given listing URL, or None if unsupported."""
    from urllib.parse import urlparse

    host = urlparse(url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    parser_cls = PARSERS.get(host)
    if parser_cls is None:
        return None
    return parser_cls()
