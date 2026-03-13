"""Normalizer for converting raw prices to standard rune values."""

from collections.abc import Callable
from decimal import Decimal

from ..config.rune_rates import RuneRates
from ..models.normalized_price import NormalizedPrice
from ..models.raw_price import PriceComponent, RawPrice


# Type alias for custom item value handlers
NonRuneHandler = Callable[[PriceComponent], Decimal | None]


class PriceNormalizer:
    """Normalizes raw prices to Ist/Ber/Jah values."""

    def __init__(
        self,
        rates: RuneRates | None = None,
        non_rune_handler: NonRuneHandler | None = None,
    ) -> None:
        """Initialize the normalizer.

        Args:
            rates: Rune exchange rates (defaults to standard rates)
            non_rune_handler: Optional callback to value non-rune items.
                              Should return Decimal Ist value, or None to skip.
        """
        self.rates = rates or RuneRates.default()
        self.non_rune_handler = non_rune_handler

    def normalize(self, raw_price: RawPrice) -> NormalizedPrice:
        """Normalize a raw price to standard rune values."""
        # Handle make offer
        if raw_price.is_make_offer:
            return NormalizedPrice.zero(raw_price)

        # Handle empty price
        if not raw_price.has_components:
            return NormalizedPrice.zero(raw_price)

        # Calculate total Ist value
        total_ist = Decimal(0)

        for component in raw_price.components:
            component_value = self._value_component(component)
            total_ist += component_value

        return NormalizedPrice.from_ist(
            raw_price=raw_price,
            ist_value=total_ist,
            ber_rate=self.rates.ber_rate,
            jah_rate=self.rates.jah_rate,
        )

    def _value_component(self, component: PriceComponent) -> Decimal:
        """Calculate the Ist value of a single component."""
        if component.is_rune and component.rune:
            rune_value = self.rates.get_ist_value(component.rune)
            return rune_value * component.quantity

        # Non-rune item
        if self.non_rune_handler:
            value = self.non_rune_handler(component)
            if value is not None:
                return value * component.quantity

        # Unknown item, no value
        return Decimal(0)

    def normalize_all(self, raw_prices: list[RawPrice]) -> list[NormalizedPrice]:
        """Normalize a list of raw prices."""
        return [self.normalize(rp) for rp in raw_prices]
