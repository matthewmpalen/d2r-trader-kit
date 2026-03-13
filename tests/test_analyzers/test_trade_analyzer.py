"""Tests for the TradeAnalyzer."""

from decimal import Decimal
from typing import Any

import pytest

from d2r_trader_kit import PriceStats, TradeAnalyzer, TradeStats


class MockOffer:
    """Mock Offer object for testing without traderie-client."""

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


@pytest.fixture
def analyzer() -> TradeAnalyzer:
    """Create a TradeAnalyzer instance."""
    return TradeAnalyzer()


class TestPriceStats:
    """Tests for the PriceStats dataclass."""

    def test_zero(self) -> None:
        """Test creating zero stats."""
        stats = PriceStats.zero()
        assert stats.mean == Decimal(0)
        assert stats.median == Decimal(0)
        assert stats.p25 == Decimal(0)
        assert stats.p75 == Decimal(0)

    def test_str(self) -> None:
        """Test string representation."""
        stats = PriceStats(
            mean=Decimal("10.5"),
            median=Decimal("10"),
            p25=Decimal("8"),
            p75=Decimal("12"),
        )
        result = str(stats)
        assert "mean=10.50" in result
        assert "median=10.00" in result
        assert "p25=8.00" in result
        assert "p75=12.00" in result


class TestTradeStats:
    """Tests for the TradeStats dataclass."""

    def test_empty(self) -> None:
        """Test creating empty stats."""
        stats = TradeStats.empty("Shako")
        assert stats.item_name == "Shako"
        assert stats.trade_count == 0
        assert stats.has_trades is False

    def test_has_trades(self) -> None:
        """Test has_trades property."""
        stats = TradeStats(
            item_name="Shako",
            trade_count=5,
            ist_stats=PriceStats.zero(),
            ber_stats=PriceStats.zero(),
            jah_stats=PriceStats.zero(),
        )
        assert stats.has_trades is True

    def test_str_no_trades(self) -> None:
        """Test string representation with no trades."""
        stats = TradeStats.empty("Shako")
        assert str(stats) == "Shako: No trades"

    def test_str_with_trades(self) -> None:
        """Test string representation with trades."""
        stats = TradeStats(
            item_name="Shako",
            trade_count=10,
            ist_stats=PriceStats(
                mean=Decimal("1.5"),
                median=Decimal("1.5"),
                p25=Decimal("1"),
                p75=Decimal("2"),
            ),
            ber_stats=PriceStats.zero(),
            jah_stats=PriceStats.zero(),
        )
        result = str(stats)
        assert "Shako (10 trades)" in result
        assert "Ist:" in result


class TestTradeAnalyzer:
    """Tests for the TradeAnalyzer class."""

    def test_analyze_single_trade(self, analyzer: TradeAnalyzer) -> None:
        """Test analyzing a single trade."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
        ]
        result = analyzer.analyze(offers)

        assert "Shako" in result
        stats = result["Shako"]
        assert stats.trade_count == 1
        assert stats.ist_stats.mean == Decimal("2")
        assert stats.ist_stats.median == Decimal("2")

    def test_analyze_multiple_trades_same_item(self, analyzer: TradeAnalyzer) -> None:
        """Test analyzing multiple trades for the same item."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 1}]),
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Shako", [{"name": "Ist", "quantity": 3}]),
        ]
        result = analyzer.analyze(offers)

        stats = result["Shako"]
        assert stats.trade_count == 3
        assert stats.ist_stats.mean == Decimal("2")  # (1+2+3)/3
        assert stats.ist_stats.median == Decimal("2")

    def test_analyze_multiple_items(self, analyzer: TradeAnalyzer) -> None:
        """Test analyzing trades for multiple items."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Enigma", [{"name": "Ber", "quantity": 2}]),
        ]
        result = analyzer.analyze(offers)

        assert "Shako" in result
        assert "Enigma" in result
        assert result["Shako"].trade_count == 1
        assert result["Enigma"].trade_count == 1

    def test_analyze_skips_non_completed(self, analyzer: TradeAnalyzer) -> None:
        """Test that non-completed offers are skipped."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}], status="completed"),
            MockOffer("Shako", [{"name": "Ist", "quantity": 5}], status="pending"),
            MockOffer("Shako", [{"name": "Ist", "quantity": 10}], status="denied"),
        ]
        result = analyzer.analyze(offers)

        stats = result["Shako"]
        assert stats.trade_count == 1
        assert stats.ist_stats.mean == Decimal("2")

    def test_analyze_skips_empty_price(self, analyzer: TradeAnalyzer) -> None:
        """Test that empty prices are skipped."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Shako", []),  # Empty price
        ]
        result = analyzer.analyze(offers)

        assert result["Shako"].trade_count == 1

    def test_analyze_skips_make_offer(self, analyzer: TradeAnalyzer) -> None:
        """Test that Make Offer prices are skipped."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Shako", [{"name": "Make Offer"}]),
        ]
        result = analyzer.analyze(offers)

        assert result["Shako"].trade_count == 1

    def test_analyze_complex_price(self, analyzer: TradeAnalyzer) -> None:
        """Test analyzing trades with complex prices."""
        offers = [
            MockOffer("Enigma", [
                {"name": "Jah", "quantity": 1},
                {"name": "Ber", "quantity": 1},
            ]),
        ]
        result = analyzer.analyze(offers)

        stats = result["Enigma"]
        # Jah (18) + Ber (21) = 39 Ist
        assert stats.ist_stats.mean == Decimal("39")

    def test_analyze_ber_jah_conversion(self, analyzer: TradeAnalyzer) -> None:
        """Test that Ber and Jah values are calculated correctly."""
        offers = [
            MockOffer("Test Item", [{"name": "Ist", "quantity": 21}]),
        ]
        result = analyzer.analyze(offers)

        stats = result["Test Item"]
        assert stats.ist_stats.mean == Decimal("21")
        assert stats.ber_stats.mean == Decimal("1")  # 21 Ist = 1 Ber

    def test_analyze_single_item(self, analyzer: TradeAnalyzer) -> None:
        """Test analyze_single_item method."""
        offers = [
            MockOffer("Shako", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Enigma", [{"name": "Ber", "quantity": 2}]),
            MockOffer("Shako", [{"name": "Ist", "quantity": 3}]),
        ]
        result = analyzer.analyze_single_item(offers, "Shako")

        assert result.item_name == "Shako"
        assert result.trade_count == 2

    def test_analyze_single_item_not_found(self, analyzer: TradeAnalyzer) -> None:
        """Test analyze_single_item with no matching trades."""
        offers = [
            MockOffer("Enigma", [{"name": "Ber", "quantity": 2}]),
        ]
        result = analyzer.analyze_single_item(offers, "Shako")

        assert result.item_name == "Shako"
        assert result.trade_count == 0
        assert result.has_trades is False

    def test_analyze_empty_list(self, analyzer: TradeAnalyzer) -> None:
        """Test analyzing empty offer list."""
        result = analyzer.analyze([])
        assert result == {}

    def test_quartiles_with_multiple_values(self, analyzer: TradeAnalyzer) -> None:
        """Test quartile calculation with enough values."""
        offers = [
            MockOffer("Item", [{"name": "Ist", "quantity": 1}]),
            MockOffer("Item", [{"name": "Ist", "quantity": 2}]),
            MockOffer("Item", [{"name": "Ist", "quantity": 3}]),
            MockOffer("Item", [{"name": "Ist", "quantity": 4}]),
            MockOffer("Item", [{"name": "Ist", "quantity": 5}]),
        ]
        result = analyzer.analyze(offers)

        stats = result["Item"]
        assert stats.ist_stats.mean == Decimal("3")
        assert stats.ist_stats.median == Decimal("3")
        # p25 and p75 should be calculated
        assert stats.ist_stats.p25 < stats.ist_stats.median
        assert stats.ist_stats.p75 > stats.ist_stats.median

    def test_analyze_low_value_runes_skipped(self, analyzer: TradeAnalyzer) -> None:
        """Test that trades with only low-value runes (0 Ist) are skipped."""
        offers = [
            MockOffer("Item", [{"name": "El", "quantity": 10}]),  # 0 value
            MockOffer("Item", [{"name": "Ist", "quantity": 1}]),  # Has value
        ]
        result = analyzer.analyze(offers)

        # Only the Ist trade should count
        assert result["Item"].trade_count == 1
