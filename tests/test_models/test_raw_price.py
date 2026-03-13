"""Tests for raw price models."""

import pytest

from d2r_trader_kit import PriceComponent, RawPrice, Rune


class TestPriceComponent:
    """Tests for the PriceComponent dataclass."""

    def test_from_rune(self) -> None:
        """Test creating a rune component."""
        component = PriceComponent.from_rune(Rune.BER, 2)
        assert component.name == "Ber"
        assert component.quantity == 2
        assert component.rune == Rune.BER
        assert component.is_rune is True

    def test_from_item(self) -> None:
        """Test creating an item component."""
        component = PriceComponent.from_item("Shako", 1)
        assert component.name == "Shako"
        assert component.quantity == 1
        assert component.rune is None
        assert component.is_rune is False

    def test_str_single(self) -> None:
        """Test string representation with quantity 1."""
        component = PriceComponent.from_rune(Rune.BER, 1)
        assert str(component) == "Ber"

    def test_str_multiple(self) -> None:
        """Test string representation with quantity > 1."""
        component = PriceComponent.from_rune(Rune.IST, 3)
        assert str(component) == "3x Ist"

    def test_immutable(self) -> None:
        """Test that PriceComponent is immutable."""
        component = PriceComponent.from_rune(Rune.BER, 1)
        with pytest.raises(AttributeError):
            component.quantity = 2  # type: ignore


class TestRawPrice:
    """Tests for the RawPrice dataclass."""

    def test_make_offer(self) -> None:
        """Test creating a Make Offer price."""
        price = RawPrice.make_offer()
        assert price.is_make_offer is True
        assert price.has_components is False
        assert str(price) == "Make Offer"

    def test_empty(self) -> None:
        """Test creating an empty price."""
        price = RawPrice.empty()
        assert price.is_make_offer is False
        assert price.has_components is False
        assert str(price) == "No Price"

    def test_with_components(self) -> None:
        """Test creating a price with components."""
        components = (
            PriceComponent.from_rune(Rune.JAH, 1),
            PriceComponent.from_rune(Rune.BER, 1),
        )
        price = RawPrice(components=components, original_data={})
        assert price.has_components is True
        assert price.is_make_offer is False
        assert str(price) == "Jah + Ber"

    def test_rune_components(self) -> None:
        """Test filtering rune components."""
        components = (
            PriceComponent.from_rune(Rune.IST, 2),
            PriceComponent.from_item("Shako", 1),
            PriceComponent.from_rune(Rune.UM, 1),
        )
        price = RawPrice(components=components, original_data={})

        rune_components = price.rune_components
        assert len(rune_components) == 2
        assert rune_components[0].rune == Rune.IST
        assert rune_components[1].rune == Rune.UM

    def test_non_rune_components(self) -> None:
        """Test filtering non-rune components."""
        components = (
            PriceComponent.from_rune(Rune.IST, 2),
            PriceComponent.from_item("Shako", 1),
            PriceComponent.from_item("Torch", 1),
        )
        price = RawPrice(components=components, original_data={})

        non_rune = price.non_rune_components
        assert len(non_rune) == 2
        assert non_rune[0].name == "Shako"
        assert non_rune[1].name == "Torch"

    def test_original_data_preserved(self) -> None:
        """Test that original data is preserved."""
        original = {"id": 123, "price": [{"name": "Ber"}]}
        price = RawPrice(components=(), original_data=original)
        assert price.original_data == original

    def test_immutable(self) -> None:
        """Test that RawPrice is immutable."""
        price = RawPrice.empty()
        with pytest.raises(AttributeError):
            price.is_make_offer = True  # type: ignore
