"""Rune enumeration and related types for D2R trading."""

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class Rune(Enum):
    """D2R runes ordered by value (low to high)."""

    EL = "El"
    ELD = "Eld"
    TIR = "Tir"
    NEF = "Nef"
    ETH = "Eth"
    ITH = "Ith"
    TAL = "Tal"
    RAL = "Ral"
    ORT = "Ort"
    THUL = "Thul"
    AMN = "Amn"
    SOL = "Sol"
    SHAEL = "Shael"
    DOL = "Dol"
    HEL = "Hel"
    IO = "Io"
    LUM = "Lum"
    KO = "Ko"
    FAL = "Fal"
    LEM = "Lem"
    PUL = "Pul"
    UM = "Um"
    MAL = "Mal"
    IST = "Ist"
    GUL = "Gul"
    VEX = "Vex"
    OHM = "Ohm"
    LO = "Lo"
    SUR = "Sur"
    BER = "Ber"
    JAH = "Jah"
    CHAM = "Cham"
    ZOD = "Zod"

    @classmethod
    def from_string(cls, name: str) -> "Rune | None":
        """Parse a rune name (case-insensitive)."""
        normalized = name.strip().lower()
        for rune in cls:
            if rune.value.lower() == normalized:
                return rune
        return None


@dataclass(frozen=True, slots=True)
class RuneAmount:
    """A quantity of a specific rune."""

    rune: Rune
    quantity: int = 1

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError(f"Quantity must be positive, got {self.quantity}")

    def to_ist(self, ist_values: dict[Rune, Decimal]) -> Decimal:
        """Convert this rune amount to Ist value."""
        return ist_values.get(self.rune, Decimal(0)) * self.quantity
