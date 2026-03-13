"""Analyzer for completed trade statistics."""

from collections import defaultdict
from decimal import Decimal
from statistics import mean, median, quantiles
from typing import Any, Protocol

from ..models.normalized_price import NormalizedPrice
from ..models.trade_stats import PriceStats, TradeStats
from ..normalizers.price_normalizer import PriceNormalizer
from ..parsers.price_parser import PriceParser


class OfferProtocol(Protocol):
    """Protocol for Traderie Offer objects (duck typing for testability)."""

    @property
    def item_name(self) -> str:
        """The name of the item being traded."""
        ...

    @property
    def offer_items(self) -> list[dict[str, Any]]:
        """The items offered in the trade (the price paid)."""
        ...

    @property
    def status(self) -> str:
        """The status of the offer."""
        ...


class TradeAnalyzer:
    """Analyzes completed trades to compute price statistics."""

    def __init__(
        self,
        parser: PriceParser | None = None,
        normalizer: PriceNormalizer | None = None,
    ) -> None:
        """Initialize the analyzer.

        Args:
            parser: PriceParser for parsing offer_items (defaults to new instance)
            normalizer: PriceNormalizer for normalizing prices (defaults to new instance)
        """
        self.parser = parser or PriceParser()
        self.normalizer = normalizer or PriceNormalizer()

    def analyze(self, offers: list[OfferProtocol]) -> dict[str, TradeStats]:
        """Analyze a list of offers and compute statistics per item.

        Args:
            offers: List of Offer objects from the Traderie API

        Returns:
            Dictionary mapping item names to their TradeStats
        """
        # Group normalized prices by item name
        prices_by_item: dict[str, list[NormalizedPrice]] = defaultdict(list)

        for offer in offers:
            # Skip non-completed offers
            if offer.status != "completed":
                continue

            # Parse the offer_items directly
            raw_price = self.parser.parse_items(offer.offer_items)

            # Skip make-offer or empty prices
            if raw_price.is_make_offer or not raw_price.has_components:
                continue

            # Normalize the price
            normalized = self.normalizer.normalize(raw_price)

            # Skip zero-value prices
            if not normalized.has_value:
                continue

            prices_by_item[offer.item_name].append(normalized)

        # Compute statistics for each item
        return {
            item_name: self._compute_stats(item_name, prices)
            for item_name, prices in prices_by_item.items()
        }

    def analyze_single_item(
        self, offers: list[OfferProtocol], item_name: str
    ) -> TradeStats:
        """Analyze offers for a single item.

        Args:
            offers: List of Offer objects from the Traderie API
            item_name: The item name to filter for

        Returns:
            TradeStats for the specified item
        """
        filtered = [o for o in offers if o.item_name == item_name]
        stats = self.analyze(filtered)
        return stats.get(item_name, TradeStats.empty(item_name))

    def _compute_stats(
        self, item_name: str, prices: list[NormalizedPrice]
    ) -> TradeStats:
        """Compute statistics from a list of normalized prices."""
        if not prices:
            return TradeStats.empty(item_name)

        ist_values = [p.ist_value for p in prices]
        ber_values = [p.ber_value for p in prices]
        jah_values = [p.jah_value for p in prices]

        return TradeStats(
            item_name=item_name,
            trade_count=len(prices),
            ist_stats=self._compute_price_stats(ist_values),
            ber_stats=self._compute_price_stats(ber_values),
            jah_stats=self._compute_price_stats(jah_values),
        )

    def _compute_price_stats(self, values: list[Decimal]) -> PriceStats:
        """Compute statistics for a list of price values."""
        if not values:
            return PriceStats.zero()

        # Convert to float for statistics calculations, then back to Decimal
        float_values = [float(v) for v in values]

        # Calculate mean and median
        mean_val = Decimal(str(mean(float_values)))
        median_val = Decimal(str(median(float_values)))

        # Calculate quartiles (need at least 1 value)
        if len(float_values) >= 2:
            # quantiles with n=4 gives [Q1, Q2, Q3]
            quarts = quantiles(float_values, n=4)
            p25_val = Decimal(str(quarts[0]))
            p75_val = Decimal(str(quarts[2]))
        else:
            # With only 1 value, all stats are that value
            p25_val = median_val
            p75_val = median_val

        return PriceStats(
            mean=mean_val,
            median=median_val,
            p25=p25_val,
            p75=p75_val,
        )
