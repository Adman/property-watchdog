"""Base parser interface for property portals."""

from abc import ABC, abstractmethod

from property_watchdog.models import Property


class BaseParser(ABC):
    """Abstract base for listing parsers."""

    @abstractmethod
    def fetch_all_properties(self, listing_url: str, *, proxy: str | None = None) -> list[Property]:
        """Fetch and parse all properties from the listing (all pages). Return list of Property."""
        ...
