"""Parser for Traderie prices."""

from typing import Any, Protocol

from ..exceptions import ParseError
from ..models.raw_price import PriceComponent, RawPrice
from ..models.rune import Rune


class ListingProtocol(Protocol):
    """Protocol for Traderie Listing objects (duck typing for testability)."""

    @property
    def price(self) -> list[dict[str, Any]] | None:
        """The price field from the listing."""
        ...


class PriceParser:
    """Parser for extracting prices from Traderie data."""

    MAKE_OFFER_INDICATORS = frozenset({"make offer", "offer", "offers"})

    def parse_items(
        self,
        items: list[dict[str, Any]] | None,
        original_data: dict[str, Any] | None = None,
    ) -> RawPrice:
        """Parse a list of price items into a RawPrice.

        This is the core parsing method. Use this directly when you have
        raw price items (e.g., from Offer.offer_items).

        Args:
            items: List of price item dicts, e.g., [{"name": "Ber", "quantity": 1}]
            original_data: Optional original data to preserve in the RawPrice

        Returns:
            Parsed RawPrice
        """
        original = original_data or {}

        if items is None:
            return RawPrice.empty(original)

        if not isinstance(items, list):
            return RawPrice.empty(original)

        if len(items) == 0:
            return RawPrice.empty(original)

        if self._is_make_offer(items):
            return RawPrice.make_offer(original)

        components = self._parse_components(items)
        return RawPrice(
            components=tuple(components),
            original_data=original,
        )

    def parse(self, listing: ListingProtocol) -> RawPrice:
        """Parse a Traderie Listing into a RawPrice.

        Args:
            listing: A Listing object with a price property

        Returns:
            Parsed RawPrice
        """
        return self.parse_items(listing.price, {"source": "listing"})

    def parse_dict(self, data: dict[str, Any]) -> RawPrice:
        """Parse a raw dictionary containing a 'price' key.

        Args:
            data: Dictionary with a 'price' key containing price items

        Returns:
            Parsed RawPrice with original data preserved
        """
        return self.parse_items(data.get("price"), data)

    def _is_make_offer(self, items: list[dict[str, Any]]) -> bool:
        """Check if the price indicates 'Make Offer'."""
        if len(items) != 1:
            return False

        item = items[0]
        name = item.get("name", "").lower().strip()
        return name in self.MAKE_OFFER_INDICATORS

    def _parse_components(self, items: list[dict[str, Any]]) -> list[PriceComponent]:
        """Parse price items into components."""
        components: list[PriceComponent] = []

        for item in items:
            try:
                component = self._parse_single_component(item)
                if component:
                    components.append(component)
            except Exception as e:
                raise ParseError(f"Failed to parse price item: {item}") from e

        return components

    def _parse_single_component(self, item: dict[str, Any]) -> PriceComponent | None:
        """Parse a single price item into a component."""
        name = item.get("name", "").strip()
        if not name:
            return None

        # Get quantity (default to 1)
        quantity = item.get("quantity", 1)
        if isinstance(quantity, str):
            try:
                quantity = int(quantity)
            except ValueError:
                quantity = 1
        quantity = max(1, int(quantity))

        # Check if this is a rune
        rune = Rune.from_string(name)
        if rune:
            return PriceComponent.from_rune(rune, quantity)

        return PriceComponent.from_item(name, quantity)
