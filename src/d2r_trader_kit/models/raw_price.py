"""Raw price models for parsed Traderie listings."""

from dataclasses import dataclass
from typing import Any

from .rune import Rune


@dataclass(frozen=True, slots=True)
class PriceComponent:
    """A single component of a price (e.g., '2x Ist' or 'Shako')."""

    name: str
    quantity: int = 1
    rune: Rune | None = None

    @classmethod
    def from_rune(cls, rune: Rune, quantity: int = 1) -> "PriceComponent":
        """Create a price component from a rune."""
        return cls(name=rune.value, quantity=quantity, rune=rune)

    @classmethod
    def from_item(cls, name: str, quantity: int = 1) -> "PriceComponent":
        """Create a price component from a non-rune item."""
        return cls(name=name, quantity=quantity, rune=None)

    @property
    def is_rune(self) -> bool:
        """Check if this component is a rune."""
        return self.rune is not None

    def __str__(self) -> str:
        if self.quantity == 1:
            return self.name
        return f"{self.quantity}x {self.name}"


@dataclass(frozen=True, slots=True)
class RawPrice:
    """Parsed price from a Traderie listing."""

    components: tuple[PriceComponent, ...]
    original_data: dict[str, Any]
    is_make_offer: bool = False

    @classmethod
    def make_offer(cls, original_data: dict[str, Any] | None = None) -> "RawPrice":
        """Create a 'Make Offer' price."""
        return cls(
            components=(),
            original_data=original_data or {},
            is_make_offer=True,
        )

    @classmethod
    def empty(cls, original_data: dict[str, Any] | None = None) -> "RawPrice":
        """Create an empty price (no components, not make offer)."""
        return cls(
            components=(),
            original_data=original_data or {},
            is_make_offer=False,
        )

    @property
    def has_components(self) -> bool:
        """Check if this price has any components."""
        return len(self.components) > 0

    @property
    def rune_components(self) -> tuple[PriceComponent, ...]:
        """Get only the rune components."""
        return tuple(c for c in self.components if c.is_rune)

    @property
    def non_rune_components(self) -> tuple[PriceComponent, ...]:
        """Get only the non-rune components."""
        return tuple(c for c in self.components if not c.is_rune)

    def __str__(self) -> str:
        if self.is_make_offer:
            return "Make Offer"
        if not self.has_components:
            return "No Price"
        return " + ".join(str(c) for c in self.components)
