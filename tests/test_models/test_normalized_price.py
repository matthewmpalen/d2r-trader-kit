"""Tests for normalized price models."""

from decimal import Decimal

import pytest

from d2r_trader_kit import NormalizedPrice, PriceComponent, RawPrice, Rune


class TestNormalizedPrice:
    """Tests for the NormalizedPrice dataclass."""

    def test_from_ist(self) -> None:
        """Test creating normalized price from Ist value."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.BER, 1),),
            original_data={},
        )
        normalized = NormalizedPrice.from_ist(
            raw_price=raw,
            ist_value=Decimal("21"),
            ber_rate=Decimal("21"),
            jah_rate=Decimal("18"),
        )

        assert normalized.ist_value == Decimal("21")
        assert normalized.ber_value == Decimal("1")
        assert normalized.jah_value == Decimal("21") / Decimal("18")

    def test_zero(self) -> None:
        """Test creating zero-value normalized price."""
        raw = RawPrice.empty()
        normalized = NormalizedPrice.zero(raw)

        assert normalized.ist_value == Decimal("0")
        assert normalized.ber_value == Decimal("0")
        assert normalized.jah_value == Decimal("0")
        assert normalized.has_value is False

    def test_make_offer(self) -> None:
        """Test normalized price for Make Offer."""
        raw = RawPrice.make_offer()
        normalized = NormalizedPrice.zero(raw)

        assert normalized.is_make_offer is True
        assert str(normalized) == "Make Offer"

    def test_has_value(self) -> None:
        """Test has_value property."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.IST, 1),),
            original_data={},
        )
        normalized = NormalizedPrice.from_ist(
            raw_price=raw,
            ist_value=Decimal("1"),
            ber_rate=Decimal("21"),
            jah_rate=Decimal("18"),
        )

        assert normalized.has_value is True

    def test_str_with_value(self) -> None:
        """Test string representation with value."""
        raw = RawPrice(
            components=(PriceComponent.from_rune(Rune.BER, 1),),
            original_data={},
        )
        normalized = NormalizedPrice.from_ist(
            raw_price=raw,
            ist_value=Decimal("21"),
            ber_rate=Decimal("21"),
            jah_rate=Decimal("18"),
        )

        result = str(normalized)
        assert "21.00 Ist" in result
        assert "1.000 Ber" in result

    def test_immutable(self) -> None:
        """Test that NormalizedPrice is immutable."""
        raw = RawPrice.empty()
        normalized = NormalizedPrice.zero(raw)
        with pytest.raises(AttributeError):
            normalized.ist_value = Decimal("100")  # type: ignore
