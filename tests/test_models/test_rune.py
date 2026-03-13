"""Tests for rune models."""

from decimal import Decimal

import pytest

from d2r_trader_kit import Rune, RuneAmount


class TestRune:
    """Tests for the Rune enum."""

    def test_from_string_valid(self) -> None:
        """Test parsing valid rune names."""
        assert Rune.from_string("Ber") == Rune.BER
        assert Rune.from_string("ber") == Rune.BER
        assert Rune.from_string("BER") == Rune.BER
        assert Rune.from_string("  Ber  ") == Rune.BER

    def test_from_string_invalid(self) -> None:
        """Test parsing invalid rune names."""
        assert Rune.from_string("NotARune") is None
        assert Rune.from_string("") is None
        assert Rune.from_string("   ") is None

    def test_all_runes_parseable(self) -> None:
        """Test that all runes can be parsed by their value."""
        for rune in Rune:
            parsed = Rune.from_string(rune.value)
            assert parsed == rune


class TestRuneAmount:
    """Tests for the RuneAmount dataclass."""

    def test_create_default_quantity(self) -> None:
        """Test creating a rune amount with default quantity."""
        amount = RuneAmount(Rune.BER)
        assert amount.rune == Rune.BER
        assert amount.quantity == 1

    def test_create_custom_quantity(self) -> None:
        """Test creating a rune amount with custom quantity."""
        amount = RuneAmount(Rune.IST, 5)
        assert amount.rune == Rune.IST
        assert amount.quantity == 5

    def test_invalid_quantity(self) -> None:
        """Test that invalid quantities raise ValueError."""
        with pytest.raises(ValueError, match="positive"):
            RuneAmount(Rune.BER, 0)

        with pytest.raises(ValueError, match="positive"):
            RuneAmount(Rune.BER, -1)

    def test_to_ist(self) -> None:
        """Test converting rune amount to Ist value."""
        ist_values = {Rune.BER: Decimal("21"), Rune.IST: Decimal("1")}

        amount = RuneAmount(Rune.BER, 2)
        assert amount.to_ist(ist_values) == Decimal("42")

        amount = RuneAmount(Rune.IST, 3)
        assert amount.to_ist(ist_values) == Decimal("3")

    def test_to_ist_unknown_rune(self) -> None:
        """Test converting unknown rune returns zero."""
        ist_values = {Rune.BER: Decimal("21")}
        amount = RuneAmount(Rune.EL, 1)
        assert amount.to_ist(ist_values) == Decimal("0")

    def test_immutable(self) -> None:
        """Test that RuneAmount is immutable."""
        amount = RuneAmount(Rune.BER, 1)
        with pytest.raises(AttributeError):
            amount.quantity = 2  # type: ignore
