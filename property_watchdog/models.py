"""Data models for property listings."""

from dataclasses import dataclass


@dataclass
class Property:
    """A single property listing."""

    link: str | None
    title: str | None
    address: str | None
    rooms: str | None
    square_meters: str | None
    price: str | None

    def __post_init__(self) -> None:
        """Normalize empty strings to None."""
        for name in ("link", "title", "address", "rooms", "square_meters", "price"):
            val = getattr(self, name)
            if val is not None and (not isinstance(val, str) or not val.strip()):
                object.__setattr__(self, name, None)
            elif isinstance(val, str):
                object.__setattr__(self, name, val.strip() or None)
