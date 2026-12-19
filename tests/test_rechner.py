"""Tests with an invented tariff. These rates are NOT official ESTV values."""

import unittest
from decimal import Decimal

from swiss_quellensteuer import Tarif, Tarifstufe, berechne

ERFUNDEN = Tarif(
    kanton="ZH",
    code="A0N",
    stufen=(
        Tarifstufe(0, Decimal("0")),
        Tarifstufe(300_000, Decimal("2.50")),
        Tarifstufe(600_000, Decimal("7.25")),
    ),
)


class Berechne(unittest.TestCase):
    def test_below_first_threshold_is_zero(self):
        self.assertEqual(berechne(ERFUNDEN, 299_999).steuer_rappen, 0)

    def test_bracket_rate_times_wage(self):
        e = berechne(ERFUNDEN, 400_000)
        self.assertEqual(e.steuer_rappen, 10_000)
        self.assertEqual(e.satz_prozent, Decimal("2.50"))
        self.assertEqual((e.kanton, e.tarifcode, e.stufe_ab_rappen), ("ZH", "A0N", 300_000))

    def test_exact_threshold_uses_new_bracket(self):
        self.assertEqual(berechne(ERFUNDEN, 600_000).steuer_rappen, 43_500)

    def test_rounds_half_up_to_rappen(self):
        # 2.5 % of 300'001 Rappen = 7'500.025 -> 7'500
        self.assertEqual(berechne(ERFUNDEN, 300_001).steuer_rappen, 7_500)
        # 2.5 % of 300'020 Rappen = 7'500.5 -> 7'501
        self.assertEqual(berechne(ERFUNDEN, 300_020).steuer_rappen, 7_501)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            berechne(ERFUNDEN, -1)
        with self.assertRaises(TypeError):
            berechne(ERFUNDEN, 4000.0)
        with self.assertRaises(TypeError):
            berechne(ERFUNDEN, True)


class TarifPruefung(unittest.TestCase):
    def test_unknown_canton(self):
        with self.assertRaises(ValueError):
            Tarif("XX", "A0N", (Tarifstufe(0, Decimal("1")),))

    def test_float_rate_refused(self):
        with self.assertRaises(TypeError):
            Tarif("ZH", "A0N", (Tarifstufe(0, 1.5),))

    def test_brackets_must_start_at_zero_and_rise(self):
        with self.assertRaises(ValueError):
            Tarif("ZH", "A0N", (Tarifstufe(100, Decimal("1")),))
        with self.assertRaises(ValueError):
            Tarif("ZH", "A0N", (Tarifstufe(0, Decimal("1")), Tarifstufe(0, Decimal("2"))))


if __name__ == "__main__":
    unittest.main()
