"""Configurable rune exchange rates."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

from ..exceptions import ConfigurationError
from ..models.rune import Rune

# Default rune values in Ist
# Based on typical market rates (subject to change)
DEFAULT_IST_VALUES: dict[Rune, Decimal] = {
    # Low runes (negligible value)
    Rune.EL: Decimal("0"),
    Rune.ELD: Decimal("0"),
    Rune.TIR: Decimal("0"),
    Rune.NEF: Decimal("0"),
    Rune.ETH: Decimal("0"),
    Rune.ITH: Decimal("0"),
    Rune.TAL: Decimal("0"),
    Rune.RAL: Decimal("0"),
    Rune.ORT: Decimal("0"),
    Rune.THUL: Decimal("0"),
    Rune.AMN: Decimal("0"),
    Rune.SOL: Decimal("0"),
    Rune.SHAEL: Decimal("0"),
    Rune.DOL: Decimal("0"),
    Rune.HEL: Decimal("0"),
    Rune.IO: Decimal("0"),
    Rune.LUM: Decimal("0"),
    Rune.KO: Decimal("0"),
    Rune.FAL: Decimal("0"),
    # Mid runes (tradeable value)
    Rune.LEM: Decimal("0.125"),  # 1/8 Ist
    Rune.PUL: Decimal("0.25"),  # 1/4 Ist
    Rune.UM: Decimal("0.5"),  # 1/2 Ist
    Rune.MAL: Decimal("0.75"),  # 3/4 Ist
    Rune.IST: Decimal("1"),  # Base currency
    Rune.GUL: Decimal("1.5"),  # 1.5 Ist
    Rune.VEX: Decimal("3"),  # 3 Ist
    Rune.OHM: Decimal("6"),  # 6 Ist
    Rune.LO: Decimal("10"),  # 10 Ist
    Rune.SUR: Decimal("11"),  # 11 Ist
    # High runes
    Rune.BER: Decimal("21"),  # 21 Ist
    Rune.JAH: Decimal("18"),  # 18 Ist
    Rune.CHAM: Decimal("3"),  # 3 Ist (low demand)
    Rune.ZOD: Decimal("8"),  # 8 Ist
}


@dataclass
class RuneRates:
    """Configurable rune exchange rates."""

    ist_values: dict[Rune, Decimal] = field(default_factory=lambda: DEFAULT_IST_VALUES.copy())

    @classmethod
    def default(cls) -> RuneRates:
        """Create rates with default values."""
        return cls()

    @classmethod
    def from_json(cls, path: str | Path) -> RuneRates:
        """Load rates from a JSON file."""
        path = Path(path)
        if not path.exists():
            raise ConfigurationError(f"Rune rates file not found: {path}")

        try:
            with open(path) as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in rune rates file: {e}") from e

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RuneRates:
        """Load rates from a dictionary."""
        ist_values: dict[Rune, Decimal] = {}

        for name, value in data.items():
            rune = Rune.from_string(name)
            if rune is None:
                raise ConfigurationError(f"Unknown rune: {name}")
            try:
                ist_values[rune] = Decimal(str(value))
            except (ValueError, TypeError) as e:
                raise ConfigurationError(f"Invalid value for {name}: {value}") from e

        # Start with defaults and update with provided values
        rates = cls()
        rates.ist_values.update(ist_values)
        return rates

    def get_ist_value(self, rune: Rune) -> Decimal:
        """Get the Ist value of a rune."""
        return self.ist_values.get(rune, Decimal(0))

    @property
    def ber_rate(self) -> Decimal:
        """Get the Ber rate in Ist."""
        return self.ist_values.get(Rune.BER, Decimal(21))

    @property
    def jah_rate(self) -> Decimal:
        """Get the Jah rate in Ist."""
        return self.ist_values.get(Rune.JAH, Decimal(18))

    def update_rate(self, rune: Rune, ist_value: Decimal) -> None:
        """Update the Ist value of a rune."""
        self.ist_values[rune] = ist_value

    def to_dict(self) -> dict[str, str]:
        """Export rates as a dictionary."""
        return {rune.value: str(value) for rune, value in self.ist_values.items()}

    def to_json(self, path: str | Path) -> None:
        """Save rates to a JSON file."""
        path = Path(path)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
