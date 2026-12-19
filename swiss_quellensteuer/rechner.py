"""Pure calculation: no network, no file access, no global state.

Money is handled in whole Rappen (int) and rates as Decimal percent,
so no binary floating point touches an amount.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

KANTONE = frozenset(
    "AG AI AR BE BL BS FR GE GL GR JU LU NE NW OW SG SH SO SZ TG TI UR VD VS ZG ZH".split()
)


@dataclass(frozen=True)
class Tarifstufe:
    """From this monthly gross wage (in Rappen) on, this rate applies."""

    ab_rappen: int
    satz_prozent: Decimal


@dataclass(frozen=True)
class Tarif:
    """One tariff of one canton, e.g. canton "ZH", code "A0N"."""

    kanton: str
    code: str
    stufen: tuple[Tarifstufe, ...]

    def __post_init__(self) -> None:
        if self.kanton not in KANTONE:
            raise ValueError(f"unknown canton: {self.kanton!r}")
        if not self.code:
            raise ValueError("tariff code is empty")
        if not self.stufen:
            raise ValueError("tariff has no brackets")
        grenzen = [s.ab_rappen for s in self.stufen]
        if grenzen != sorted(set(grenzen)) or grenzen[0] != 0:
            raise ValueError("brackets must start at 0 and rise strictly")
        for s in self.stufen:
            if not isinstance(s.satz_prozent, Decimal):
                raise TypeError("rate must be a Decimal, not a float")
            if not Decimal(0) <= s.satz_prozent <= Decimal(100):
                raise ValueError(f"rate out of range: {s.satz_prozent}")


@dataclass(frozen=True)
class Ergebnis:
    """What was calculated, and from what, so the result can be traced."""

    steuer_rappen: int
    satz_prozent: Decimal
    kanton: str
    tarifcode: str
    stufe_ab_rappen: int


def berechne(tarif: Tarif, bruttolohn_rappen: int) -> Ergebnis:
    """Tax for one monthly gross wage: the bracket's rate times the wage.

    Rounded half up to whole Rappen. Whether a canton rounds differently
    (e.g. to 5 Rappen) is not modelled yet; see README.
    """
    if isinstance(bruttolohn_rappen, bool) or not isinstance(bruttolohn_rappen, int):
        raise TypeError("gross wage must be an int in Rappen")
    if bruttolohn_rappen < 0:
        raise ValueError("gross wage must not be negative")
    stufe = [s for s in tarif.stufen if s.ab_rappen <= bruttolohn_rappen][-1]
    steuer = (Decimal(bruttolohn_rappen) * stufe.satz_prozent / Decimal(100)).quantize(
        Decimal(1), rounding=ROUND_HALF_UP
    )
    return Ergebnis(int(steuer), stufe.satz_prozent, tarif.kanton, tarif.code, stufe.ab_rappen)
