# swiss-quellensteuer

**Status: early example (0.0.1). Not ready for payroll use.**

A small, dependency-free Python library for the Swiss withholding tax
(Quellensteuer). This first version shows the approach; the parser for the
official ESTV tariff files comes next.

> **Disclaimer:** This is not tax advice and comes with no warranty. Always
> check results against the official calculator of the ESTV or your canton's
> tax administration.

## Approach

- **Pure functions.** No network, no file access, no global state.
- **No floating point for money.** Amounts are whole Rappen (`int`), rates
  are `Decimal` percent. A float rate is refused.
- **Traceable results.** Every result names the canton, the tariff code, the
  bracket and the rate it used.
- **No bundled tariff data.** You load the tariffs yourself from the official
  source; tests use an invented tariff, never real wages.

## Example

```python
from decimal import Decimal
from swiss_quellensteuer import Tarif, Tarifstufe, berechne

tarif = Tarif("ZH", "A0N", (            # invented rates, not official
    Tarifstufe(0, Decimal("0")),
    Tarifstufe(300_000, Decimal("2.50")),  # from CHF 3'000.00
))
e = berechne(tarif, 400_000)            # CHF 4'000.00 gross per month
print(e.steuer_rappen, e.satz_prozent)  # 10000 2.50
```

## Not yet

- Parser for the official ESTV tariff files (next step).
- Canton-specific rounding rules: results are rounded half up to whole Rappen.
- Annual wages, corrections, tax returns, UI or API.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

## Kurz auf Deutsch

Kleine Python-Library ohne Abhängigkeiten für die Schweizer Quellensteuer.
Beträge in Rappen, Sätze als Decimal, keine Steuerdaten im Repo. Keine
Steuerberatung, keine Gewähr: Ergebnisse mit dem Rechner der ESTV oder des
Kantons prüfen.

## License

MIT
