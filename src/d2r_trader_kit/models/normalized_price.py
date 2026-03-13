"""Normalized price model with Ist/Ber/Jah values."""

from dataclasses import dataclass
from decimal import Decimal

from .raw_price import RawPrice


@dataclass(frozen=True, slots=True)
class NormalizedPrice:
    """A price normalized to standard rune values."""

    raw_price: RawPrice
    ist_value: Decimal
    ber_value: Decimal
    jah_value: Decimal

    @classmethod
    def from_ist(
        cls,
        raw_price: RawPrice,
        ist_value: Decimal,
        ber_rate: Decimal,
        jah_rate: Decimal,
    ) -> "NormalizedPrice":
        """Create a normalized price from an Ist value."""
        return cls(
            raw_price=raw_price,
            ist_value=ist_value,
            ber_value=ist_value / ber_rate if ber_rate else Decimal(0),
            jah_value=ist_value / jah_rate if jah_rate else Decimal(0),
        )

    @classmethod
    def zero(cls, raw_price: RawPrice) -> "NormalizedPrice":
        """Create a zero-value normalized price."""
        return cls(
            raw_price=raw_price,
            ist_value=Decimal(0),
            ber_value=Decimal(0),
            jah_value=Decimal(0),
        )

    @property
    def is_make_offer(self) -> bool:
        """Check if this is a 'Make Offer' price."""
        return self.raw_price.is_make_offer

    @property
    def has_value(self) -> bool:
        """Check if this price has a non-zero value."""
        return self.ist_value > 0

    def __str__(self) -> str:
        if self.is_make_offer:
            return "Make Offer"
        return f"{self.ist_value:.2f} Ist ({self.ber_value:.3f} Ber, {self.jah_value:.3f} Jah)"
