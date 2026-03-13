"""Basic usage example for d2r-trader-kit."""

from decimal import Decimal
from typing import Any

from d2r_trader_kit import (
    PriceComponent,
    PriceNormalizer,
    PriceParser,
    Rune,
    RuneRates,
    TradeAnalyzer,
)


def main() -> None:
    """Demonstrate basic usage of the trading utilities."""

    # Create parser and normalizer
    parser = PriceParser()
    normalizer = PriceNormalizer()

    # Example 1: Parse a simple rune price
    print("=== Example 1: Simple Rune Price ===")
    listing_data = {"price": [{"name": "Ber", "quantity": 1}]}
    raw_price = parser.parse_dict(listing_data)
    normalized = normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Normalized: {normalized}")
    print()

    # Example 2: Parse a multi-rune price
    print("=== Example 2: Multi-Rune Price ===")
    listing_data = {
        "price": [
            {"name": "Jah", "quantity": 1},
            {"name": "Ber", "quantity": 1},
        ]
    }
    raw_price = parser.parse_dict(listing_data)
    normalized = normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Normalized: {normalized}")
    print(f"Total Ist value: {normalized.ist_value}")
    print()

    # Example 3: Handle "Make Offer" listings
    print("=== Example 3: Make Offer Listing ===")
    listing_data = {"price": [{"name": "Make Offer"}]}
    raw_price = parser.parse_dict(listing_data)
    normalized = normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Is Make Offer: {raw_price.is_make_offer}")
    print()

    # Example 4: Custom non-rune item handler
    print("=== Example 4: Custom Item Handler ===")

    def value_items(component: PriceComponent) -> Decimal | None:
        """Custom handler to value specific items."""
        item_values = {
            "shako": Decimal("1.5"),  # Harlequin Crest worth ~1.5 Ist
            "torch": Decimal("3"),  # Generic torch worth ~3 Ist
        }
        return item_values.get(component.name.lower())

    custom_normalizer = PriceNormalizer(non_rune_handler=value_items)

    listing_data = {
        "price": [
            {"name": "Shako", "quantity": 1},
            {"name": "Ist", "quantity": 2},
        ]
    }
    raw_price = parser.parse_dict(listing_data)
    normalized = custom_normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Normalized: {normalized}")
    print()

    # Example 5: Custom rune rates
    print("=== Example 5: Custom Rune Rates ===")
    custom_rates = RuneRates()
    custom_rates.update_rate(Rune.BER, Decimal("25"))  # Ber is now 25 Ist
    custom_rates.update_rate(Rune.JAH, Decimal("22"))  # Jah is now 22 Ist

    custom_normalizer = PriceNormalizer(rates=custom_rates)

    listing_data = {"price": [{"name": "Ber", "quantity": 1}]}
    raw_price = parser.parse_dict(listing_data)
    normalized = custom_normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Normalized with custom rates: {normalized}")
    print()

    # Example 6: Working with actual Listing objects (mock)
    print("=== Example 6: Mock Listing Object ===")

    class MockListing:
        """Mock Listing object matching traderie-client interface."""

        def __init__(self, price: list[dict] | None) -> None:
            self._price = price

        @property
        def price(self) -> list[dict] | None:
            return self._price

    listing = MockListing([{"name": "Lo", "quantity": 2}, {"name": "Ohm", "quantity": 1}])
    raw_price = parser.parse(listing)
    normalized = normalizer.normalize(raw_price)
    print(f"Raw: {raw_price}")
    print(f"Normalized: {normalized}")
    print(f"Ber equivalent: {normalized.ber_value:.3f}")
    print()

    # Example 7: Analyze completed trades
    print("=== Example 7: Trade Analysis ===")

    class MockOffer:
        """Mock Offer object matching traderie-client interface."""

        def __init__(
            self,
            item_name: str,
            offer_items: list[dict[str, Any]],
            status: str = "completed",
        ) -> None:
            self._item_name = item_name
            self._offer_items = offer_items
            self._status = status

        @property
        def item_name(self) -> str:
            return self._item_name

        @property
        def offer_items(self) -> list[dict[str, Any]]:
            return self._offer_items

        @property
        def status(self) -> str:
            return self._status

    # Simulate completed trades for Shako at various prices
    mock_offers = [
        MockOffer("Shako", [{"name": "Ist", "quantity": 1}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 1}, {"name": "Um", "quantity": 1}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
        MockOffer("Shako", [{"name": "Gul", "quantity": 1}]),  # 1.5 Ist
        # This one should be skipped (not completed)
        MockOffer("Shako", [{"name": "Ber", "quantity": 1}], status="pending"),
        # Another item
        MockOffer("Enigma", [{"name": "Jah", "quantity": 1}, {"name": "Ber", "quantity": 1}]),
        MockOffer("Enigma", [{"name": "Ber", "quantity": 2}]),
    ]

    analyzer = TradeAnalyzer()
    stats = analyzer.analyze(mock_offers)

    for item_name, trade_stats in stats.items():
        print(trade_stats)
        print()


if __name__ == "__main__":
    main()
