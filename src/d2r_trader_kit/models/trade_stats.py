"""Trade statistics data model."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class PriceStats:
    """Statistics for a single price denomination."""

    mean: Decimal
    median: Decimal
    p25: Decimal
    p75: Decimal

    @classmethod
    def zero(cls) -> "PriceStats":
        """Create zero-value stats."""
        return cls(
            mean=Decimal(0),
            median=Decimal(0),
            p25=Decimal(0),
            p75=Decimal(0),
        )

    def __str__(self) -> str:
        return (
            f"mean={self.mean:.2f}, median={self.median:.2f}, "
            f"p25={self.p25:.2f}, p75={self.p75:.2f}"
        )


@dataclass(frozen=True, slots=True)
class TradeStats:
    """Statistics for completed trades of an item."""

    item_name: str
    trade_count: int
    ist_stats: PriceStats
    ber_stats: PriceStats
    jah_stats: PriceStats

    @classmethod
    def empty(cls, item_name: str) -> "TradeStats":
        """Create empty stats for an item with no trades."""
        return cls(
            item_name=item_name,
            trade_count=0,
            ist_stats=PriceStats.zero(),
            ber_stats=PriceStats.zero(),
            jah_stats=PriceStats.zero(),
        )

    @property
    def has_trades(self) -> bool:
        """Check if there are any trades."""
        return self.trade_count > 0

    def __str__(self) -> str:
        if not self.has_trades:
            return f"{self.item_name}: No trades"
        return (
            f"{self.item_name} ({self.trade_count} trades)\n"
            f"  Ist: {self.ist_stats}\n"
            f"  Ber: {self.ber_stats}\n"
            f"  Jah: {self.jah_stats}"
        )
