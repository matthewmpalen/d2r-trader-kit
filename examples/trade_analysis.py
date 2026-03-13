"""Example: Analyzing completed trades from Traderie API."""

from d2r_trader_kit import TradeAnalyzer

# Uncomment below to use real API:
# from traderie_client import TraderieClient


def main() -> None:
    """Demonstrate trade analysis with the Traderie API."""

    # === Using the real Traderie API ===
    # client = TraderieClient(auth_token="your_auth_token")
    #
    # # Fetch completed trades
    # completed_offers = client.get_offers(completed=True, limit=100)
    #
    # # Analyze all trades
    # analyzer = TradeAnalyzer()
    # all_stats = analyzer.analyze(completed_offers)
    #
    # # Print stats for each item
    # for item_name, stats in sorted(all_stats.items()):
    #     if stats.trade_count >= 3:  # Only show items with enough data
    #         print(stats)
    #         print()
    #
    # # Or analyze a specific item
    # shako_stats = analyzer.analyze_single_item(completed_offers, "Shako")
    # print(f"Shako median price: {shako_stats.ist_stats.median} Ist")

    # === Demo with mock data ===
    from typing import Any

    class MockOffer:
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

    # Simulate market data
    mock_offers = [
        # Shako trades (1-2 Ist range)
        MockOffer("Shako", [{"name": "Ist", "quantity": 1}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 1}, {"name": "Um", "quantity": 1}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
        MockOffer("Shako", [{"name": "Gul", "quantity": 1}]),
        MockOffer("Shako", [{"name": "Ist", "quantity": 1}, {"name": "Mal", "quantity": 1}]),
        # Enigma trades (Jah + Ber range)
        MockOffer("Enigma", [{"name": "Jah", "quantity": 1}, {"name": "Ber", "quantity": 1}]),
        MockOffer("Enigma", [{"name": "Ber", "quantity": 2}]),
        MockOffer("Enigma", [{"name": "Jah", "quantity": 1}, {"name": "Ber", "quantity": 1}, {"name": "Ist", "quantity": 2}]),
        # Grief trades (Lo + some)
        MockOffer("Grief", [{"name": "Lo", "quantity": 1}, {"name": "Mal", "quantity": 1}]),
        MockOffer("Grief", [{"name": "Lo", "quantity": 1}]),
        MockOffer("Grief", [{"name": "Ohm", "quantity": 2}]),
    ]

    analyzer = TradeAnalyzer()
    stats = analyzer.analyze(mock_offers)

    print("=== Market Analysis ===\n")
    for item_name, trade_stats in sorted(stats.items()):
        print(trade_stats)
        print()

    # Get specific item stats
    print("=== Quick Price Check ===")
    shako = stats.get("Shako")
    if shako:
        print(f"Shako: {shako.ist_stats.median:.2f} Ist (median)")
        print(f"        {shako.ist_stats.p25:.2f} - {shako.ist_stats.p75:.2f} Ist (p25-p75)")


if __name__ == "__main__":
    main()
