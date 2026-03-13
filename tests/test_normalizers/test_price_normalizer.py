"""Tests for the PriceNormalizer."""

from decimal import Decimal

import pytest

from d2r_trader_kit import (
    NormalizedPrice,
    PriceComponent,
    PriceNormalizer,
    RawPrice,
    Rune,
    RuneRates,
)


class TestPriceNormalizer:
    """Tests for the PriceNormalizer class."""

    def test_normalize_single_rune(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing a single rune."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.BER, 1),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("21")
        assert result.ber_value == Decimal("1")

    def test_normalize_multiple_runes(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing multiple runes."""
        raw = RawPrice(
            components=(
                PriceComponent.from_rune(Rune.JAH, 1),
                PriceComponent.from_rune(Rune.BER, 1),
            ),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("39")  # 18 + 21

    def test_normalize_rune_quantity(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing rune with quantity > 1."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.IST, 3),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("3")

    def test_normalize_make_offer(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing Make Offer price."""
        raw = RawPrice.make_offer()
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("0")
        assert result.is_make_offer is True

    def test_normalize_empty(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing empty price."""
        raw = RawPrice.empty()
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("0")
        assert result.has_value is False

    def test_normalize_with_custom_rates(self, custom_rates: RuneRates) -> None:
        """Test normalizing with custom rune rates."""
        normalizer = PriceNormalizer(rates=custom_rates)
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.BER, 1),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("25")
        assert result.ber_value == Decimal("1")

    def test_normalize_non_rune_item_no_handler(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing non-rune item without handler returns zero."""
        raw = RawPrice(
            components=(PriceComponent.from_item("Shako", 1),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("0")

    def test_normalize_with_non_rune_handler(self) -> None:
        """Test normalizing with custom non-rune handler."""
        def handler(component: PriceComponent) -> Decimal | None:
            if component.name.lower() == "shako":
                return Decimal("1.5")
            return None

        normalizer = PriceNormalizer(non_rune_handler=handler)
        raw = RawPrice(
            components=(
                PriceComponent.from_item("Shako", 1),
                PriceComponent.from_rune(Rune.IST, 1),
            ),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("2.5")  # 1.5 + 1

    def test_normalize_non_rune_handler_with_quantity(self) -> None:
        """Test non-rune handler respects quantity."""
        def handler(component: PriceComponent) -> Decimal | None:
            if component.name.lower() == "shako":
                return Decimal("1.5")
            return None

        normalizer = PriceNormalizer(non_rune_handler=handler)
        raw = RawPrice(
            components=(PriceComponent.from_item("Shako", 2),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("3")  # 1.5 * 2

    def test_normalize_non_rune_handler_returns_none(self) -> None:
        """Test non-rune handler returning None skips item."""
        def handler(component: PriceComponent) -> Decimal | None:
            return None  # Skip all items

        normalizer = PriceNormalizer(non_rune_handler=handler)
        raw = RawPrice(
            components=(PriceComponent.from_item("Unknown", 1),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("0")

    def test_normalize_all(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing multiple prices at once."""
        raw_prices = [
            RawPrice(
                components=(PriceComponent.from_rune(Rune.BER, 1),),
                original_data={},
            ),
            RawPrice(
                components=(PriceComponent.from_rune(Rune.IST, 5),),
                original_data={},
            ),
        ]
        results = normalizer.normalize_all(raw_prices)

        assert len(results) == 2
        assert results[0].ist_value == Decimal("21")
        assert results[1].ist_value == Decimal("5")

    def test_normalize_low_value_runes(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing low-value runes."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.EL, 1),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ist_value == Decimal("0")

    def test_normalize_mid_runes(self, normalizer: PriceNormalizer) -> None:
        """Test normalizing mid-tier runes."""
        raw = RawPrice(
            components=(
                PriceComponent.from_rune(Rune.PUL, 1),
                PriceComponent.from_rune(Rune.UM, 1),
            ),
            original_data={},
        )
        result = normalizer.normalize(raw)

        # Pul = 0.25, Um = 0.5
        assert result.ist_value == Decimal("0.75")

    def test_ber_jah_conversion(self, normalizer: PriceNormalizer) -> None:
        """Test Ber and Jah conversion accuracy."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.IST, 21),),
            original_data={},
        )
        result = normalizer.normalize(raw)

        assert result.ber_value == Decimal("1")  # 21 Ist = 1 Ber
        # 21 Ist / 18 (Jah rate) = 1.1666...
        assert result.jah_value == Decimal("21") / Decimal("18")
