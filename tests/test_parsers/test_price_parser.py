"""Tests for the PriceParser."""

import pytest

from d2r_trader_kit import PriceParser, Rune

from ..conftest import MockListing


class TestPriceParser:
    """Tests for the PriceParser class."""

    def test_parse_items_single_rune(self, parser: PriceParser) -> None:
        """Test parsing a single rune with parse_items."""
        items = [{"name": "Ber", "quantity": 1}]
        result = parser.parse_items(items)

        assert result.has_components is True
        assert len(result.components) == 1
        assert result.components[0].rune == Rune.BER
        assert result.components[0].quantity == 1

    def test_parse_items_multiple_runes(self, parser: PriceParser) -> None:
        """Test parsing multiple runes with parse_items."""
        items = [
            {"name": "Jah", "quantity": 1},
            {"name": "Ber", "quantity": 1},
        ]
        result = parser.parse_items(items)

        assert len(result.components) == 2
        assert result.components[0].rune == Rune.JAH
        assert result.components[1].rune == Rune.BER

    def test_parse_items_none(self, parser: PriceParser) -> None:
        """Test parsing None items."""
        result = parser.parse_items(None)

        assert result.has_components is False
        assert result.is_make_offer is False

    def test_parse_items_empty(self, parser: PriceParser) -> None:
        """Test parsing empty items list."""
        result = parser.parse_items([])

        assert result.has_components is False
        assert result.is_make_offer is False

    def test_parse_items_make_offer(self, parser: PriceParser) -> None:
        """Test parsing Make Offer items."""
        items = [{"name": "Make Offer"}]
        result = parser.parse_items(items)

        assert result.is_make_offer is True
        assert result.has_components is False

    def test_parse_items_preserves_original_data(self, parser: PriceParser) -> None:
        """Test that original_data is preserved."""
        items = [{"name": "Ber", "quantity": 1}]
        original = {"source": "test", "id": 123}
        result = parser.parse_items(items, original)

        assert result.original_data == original

    def test_parse_single_rune(self, parser: PriceParser) -> None:
        """Test parsing a single rune price via parse()."""
        listing = MockListing([{"name": "Ber", "quantity": 1}])
        result = parser.parse(listing)

        assert result.has_components is True
        assert len(result.components) == 1
        assert result.components[0].rune == Rune.BER
        assert result.components[0].quantity == 1

    def test_parse_multiple_runes(self, parser: PriceParser) -> None:
        """Test parsing multiple rune price."""
        listing = MockListing([
            {"name": "Jah", "quantity": 1},
            {"name": "Ber", "quantity": 1},
        ])
        result = parser.parse(listing)

        assert len(result.components) == 2
        assert result.components[0].rune == Rune.JAH
        assert result.components[1].rune == Rune.BER

    def test_parse_rune_quantity(self, parser: PriceParser) -> None:
        """Test parsing rune with quantity > 1."""
        listing = MockListing([{"name": "Ist", "quantity": 5}])
        result = parser.parse(listing)

        assert result.components[0].quantity == 5

    def test_parse_string_quantity(self, parser: PriceParser) -> None:
        """Test parsing rune with string quantity."""
        listing = MockListing([{"name": "Ist", "quantity": "3"}])
        result = parser.parse(listing)

        assert result.components[0].quantity == 3

    def test_parse_make_offer(self, parser: PriceParser) -> None:
        """Test parsing Make Offer listing."""
        listing = MockListing([{"name": "Make Offer"}])
        result = parser.parse(listing)

        assert result.is_make_offer is True
        assert result.has_components is False

    def test_parse_offer_variants(self, parser: PriceParser) -> None:
        """Test parsing various Make Offer variants."""
        for offer_text in ["Make Offer", "make offer", "Offer", "offers"]:
            listing = MockListing([{"name": offer_text}])
            result = parser.parse(listing)
            assert result.is_make_offer is True, f"Failed for: {offer_text}"

    def test_parse_empty_price(self, parser: PriceParser) -> None:
        """Test parsing empty price list."""
        listing = MockListing([])
        result = parser.parse(listing)

        assert result.is_make_offer is False
        assert result.has_components is False

    def test_parse_none_price(self, parser: PriceParser) -> None:
        """Test parsing None price."""
        listing = MockListing(None)
        result = parser.parse(listing)

        assert result.is_make_offer is False
        assert result.has_components is False

    def test_parse_non_rune_item(self, parser: PriceParser) -> None:
        """Test parsing non-rune item."""
        listing = MockListing([{"name": "Shako", "quantity": 1}])
        result = parser.parse(listing)

        assert len(result.components) == 1
        assert result.components[0].name == "Shako"
        assert result.components[0].rune is None
        assert result.components[0].is_rune is False

    def test_parse_mixed_items(self, parser: PriceParser) -> None:
        """Test parsing mixed runes and items."""
        listing = MockListing([
            {"name": "Ist", "quantity": 2},
            {"name": "Shako", "quantity": 1},
        ])
        result = parser.parse(listing)

        assert len(result.components) == 2
        assert result.rune_components[0].rune == Rune.IST
        assert result.non_rune_components[0].name == "Shako"

    def test_parse_dict(self, parser: PriceParser) -> None:
        """Test parsing from raw dictionary."""
        data = {"price": [{"name": "Ber", "quantity": 1}]}
        result = parser.parse_dict(data)

        assert result.has_components is True
        assert result.components[0].rune == Rune.BER

    def test_parse_dict_none_price(self, parser: PriceParser) -> None:
        """Test parsing dict with None price."""
        data = {"price": None}
        result = parser.parse_dict(data)

        assert result.has_components is False

    def test_parse_dict_preserves_original_data(self, parser: PriceParser) -> None:
        """Test that parse_dict preserves the original dict."""
        data = {"price": [{"name": "Ber", "quantity": 1}], "id": 123}
        result = parser.parse_dict(data)

        assert result.original_data == data

    def test_parse_empty_name_skipped(self, parser: PriceParser) -> None:
        """Test that empty names are skipped."""
        listing = MockListing([
            {"name": "", "quantity": 1},
            {"name": "Ber", "quantity": 1},
        ])
        result = parser.parse(listing)

        assert len(result.components) == 1
        assert result.components[0].rune == Rune.BER

    def test_parse_case_insensitive_runes(self, parser: PriceParser) -> None:
        """Test that rune parsing is case insensitive."""
        for name in ["ber", "BER", "Ber", "bEr"]:
            listing = MockListing([{"name": name, "quantity": 1}])
            result = parser.parse(listing)
            assert result.components[0].rune == Rune.BER, f"Failed for: {name}"

    def test_parse_invalid_quantity_defaults_to_one(self, parser: PriceParser) -> None:
        """Test that invalid quantity defaults to 1."""
        listing = MockListing([{"name": "Ber", "quantity": "invalid"}])
        result = parser.parse(listing)

        assert result.components[0].quantity == 1

    def test_parse_negative_quantity_defaults_to_one(self, parser: PriceParser) -> None:
        """Test that negative quantity defaults to 1."""
        listing = MockListing([{"name": "Ber", "quantity": -5}])
        result = parser.parse(listing)

        assert result.components[0].quantity == 1
