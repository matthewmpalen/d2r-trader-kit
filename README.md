# d2r-trader-kit

Utilities for Diablo 2 Resurrected trading.

## Features

- **PriceParser**: Extract raw prices from Traderie API Listing and Offer objects
- **PriceNormalizer**: Convert raw prices to Ist, Ber, and Jah values
- **TradeAnalyzer**: Compute price statistics (mean, median, p25, p75) from completed trades
- **Configurable rune rates**: Update exchange rates as the market changes

## Installation

```bash
pip install d2r-trader-kit
```

## Quick Start

### Parsing and Normalizing Prices

```python
from d2r_trader_kit import PriceParser, PriceNormalizer

parser = PriceParser()
normalizer = PriceNormalizer()

# Parse from raw data
listing_data = {"price": [{"name": "Ber", "quantity": 1}]}
raw_price = parser.parse_dict(listing_data)
normalized = normalizer.normalize(raw_price)

print(f"Value: {normalized.ist_value} Ist")  # Value: 21 Ist
```

### Analyzing Completed Trades

```python
from traderie_client import TraderieClient
from d2r_trader_kit import TradeAnalyzer

# Fetch completed trades from Traderie API
client = TraderieClient(auth_token="your_token")
offers = client.get_offers(completed=True, limit=100)

# Analyze trades
analyzer = TradeAnalyzer()
stats = analyzer.analyze(offers)

# View statistics for each item
for item_name, trade_stats in stats.items():
    print(f"{item_name}: {trade_stats.ist_stats.median:.2f} Ist (median)")
    print(f"  Range: {trade_stats.ist_stats.p25:.2f} - {trade_stats.ist_stats.p75:.2f} Ist")
    print(f"  Trades: {trade_stats.trade_count}")
```

### Analyzing a Single Item

```python
from d2r_trader_kit import TradeAnalyzer

analyzer = TradeAnalyzer()

# Get stats for a specific item
shako_stats = analyzer.analyze_single_item(offers, "Shako")

print(f"Shako ({shako_stats.trade_count} trades)")
print(f"  Mean:   {shako_stats.ist_stats.mean:.2f} Ist")
print(f"  Median: {shako_stats.ist_stats.median:.2f} Ist")
print(f"  P25:    {shako_stats.ist_stats.p25:.2f} Ist")
print(f"  P75:    {shako_stats.ist_stats.p75:.2f} Ist")
```

### Custom Rune Rates

```python
from decimal import Decimal
from d2r_trader_kit import PriceNormalizer, RuneRates, Rune

# Create custom rates (e.g., for a different ladder season)
rates = RuneRates()
rates.update_rate(Rune.BER, Decimal("25"))
rates.update_rate(Rune.JAH, Decimal("22"))

normalizer = PriceNormalizer(rates=rates)
```

### Valuing Non-Rune Items

```python
from decimal import Decimal
from d2r_trader_kit import PriceParser, PriceNormalizer, PriceComponent

def value_items(component: PriceComponent) -> Decimal | None:
    """Custom handler to value specific items."""
    item_values = {
        "shako": Decimal("1.5"),
        "torch": Decimal("3"),
        "anni": Decimal("2"),
    }
    return item_values.get(component.name.lower())

parser = PriceParser()
normalizer = PriceNormalizer(non_rune_handler=value_items)

# Now non-rune items are included in the price calculation
raw_price = parser.parse_items([
    {"name": "Shako", "quantity": 1},
    {"name": "Ist", "quantity": 1},
])
normalized = normalizer.normalize(raw_price)
print(f"Value: {normalized.ist_value} Ist")  # Value: 2.5 Ist
```

## API Reference

### PriceParser

- `parse_items(items, original_data=None)` - Parse a list of price item dicts directly
- `parse(listing)` - Parse a Traderie Listing object
- `parse_dict(data)` - Parse a dict with a "price" key

### PriceNormalizer

- `normalize(raw_price)` - Convert a RawPrice to NormalizedPrice
- `normalize_all(raw_prices)` - Normalize a list of prices

### TradeAnalyzer

- `analyze(offers)` - Analyze offers and return stats per item
- `analyze_single_item(offers, item_name)` - Get stats for a specific item

### TradeStats

- `item_name` - Name of the item
- `trade_count` - Number of completed trades
- `ist_stats` - PriceStats in Ist
- `ber_stats` - PriceStats in Ber
- `jah_stats` - PriceStats in Jah

### PriceStats

- `mean` - Average price
- `median` - Median price
- `p25` - 25th percentile
- `p75` - 75th percentile

## License

MIT
