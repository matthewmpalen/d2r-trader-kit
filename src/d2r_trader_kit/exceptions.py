"""Custom exceptions for d2r-trader-kit."""


class D2RTraderKitError(Exception):
    """Base exception for d2r-trader-kit."""


class ParseError(D2RTraderKitError):
    """Error parsing a listing or price."""


class NormalizationError(D2RTraderKitError):
    """Error normalizing a price."""


class ConfigurationError(D2RTraderKitError):
    """Error in configuration (e.g., invalid rune rates)."""
