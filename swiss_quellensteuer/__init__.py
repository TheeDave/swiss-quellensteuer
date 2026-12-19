"""Swiss withholding tax (Quellensteuer) calculation from a tariff table."""

from .rechner import Ergebnis, Tarif, Tarifstufe, berechne

__all__ = ["Ergebnis", "Tarif", "Tarifstufe", "berechne"]
__version__ = "0.0.1"
