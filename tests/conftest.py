"""Shared test fixtures for d2r-trader-kit."""

from decimal import Decimal
from typing import Any

import pytest

from d2r_trader_kit import (
    PriceComponent,
    PriceNormalizer,
    PriceParser,
    RawPrice,
    Rune,
    RuneRates,
)


class MockListing:
    """Mock Listing object for testing without traderie-client."""

    def __init__(self, price: list[dict[str, Any]] | None) -> None:
        self._price = price

    @property
    def price(self) -> list[dict[str, Any]] | None:
        return self._price


@pytest.fixture
def parser() -> PriceParser:
    """Create a PriceParser instance."""
    return PriceParser()


@pytest.fixture
def normalizer() -> PriceNormalizer:
    """Create a PriceNormalizer with default rates."""
    return PriceNormalizer()


@pytest.fixture
def custom_rates() -> RuneRates:
    """Create custom rune rates for testing."""
    rates = RuneRates()
    rates.update_rate(Rune.BER, Decimal("25"))
    rates.update_rate(Rune.JAH, Decimal("20"))
    return rates


@pytest.fixture
def mock_listing_ber() -> MockListing:
    """Mock listing with 1 Ber price."""
    return MockListing([{"name": "Ber", "quantity": 1}])


@pytest.fixture
def mock_listing_jah_ber() -> MockListing:
    """Mock listing with Jah + Ber price."""
    return MockListing([
        {"name": "Jah", "quantity": 1},
        {"name": "Ber", "quantity": 1},
    ])


@pytest.fixture
def mock_listing_make_offer() -> MockListing:
    """Mock listing with Make Offer price."""
    return MockListing([{"name": "Make Offer"}])


@pytest.fixture
def mock_listing_empty() -> MockListing:
    """Mock listing with empty price."""
    return MockListing([])


@pytest.fixture
def mock_listing_none() -> MockListing:
    """Mock listing with None price."""
    return MockListing(None)


@pytest.fixture
def mock_listing_mixed() -> MockListing:
    """Mock listing with runes and non-rune items."""
    return MockListing([
        {"name": "Ist", "quantity": 2},
        {"name": "Shako", "quantity": 1},
    ])


@pytest.fixture
def raw_price_ber() -> RawPrice:
    """Raw price with 1 Ber."""
    return RawPrice(
        components=(PriceComponent.from_rune(Rune.BER, 1),),
        original_data={},
    )


@pytest.fixture
def raw_price_jah_ber() -> RawPrice:
    """Raw price with Jah + Ber."""
    return RawPrice(
        components=(
            PriceComponent.from_rune(Rune.JAH, 1),
            PriceComponent.from_rune(Rune.BER, 1),
        ),
        original_data={},
    )


@pytest.fixture
def raw_price_make_offer() -> RawPrice:
    """Raw price for Make Offer."""
    return RawPrice.make_offer()
