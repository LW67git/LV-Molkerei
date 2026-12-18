import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from datetime import date, timedelta

from model import ModelError
from tests.hilfen import neues_model, joghurt_daten, in_tagen


class TestBestandBuchen(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)
        self.nr = self.model.add_product(joghurt_daten()).artikel_nr
        self.model.change_stock(self.nr, "ZUGANG", 40, mhd=in_tagen(10))

    def bestand(self):
        return self.model.get_product(self.nr).bestand

    def test_zugang_erhoeht_bestand(self):
        print(f"\n    -> Bestand nach Zugang: {self.bestand()} Stk")
        self.assertEqual(self.bestand(), 40)

    def test_abgang_von_genau_dem_bestand_ist_erlaubt(self):
        self.model.change_stock(self.nr, "ABGANG", 40, grund="Bruch")
        self.assertEqual(self.bestand(), 0)

    def test_abgang_ueber_bestand_wird_abgelehnt(self):
        with self.assertRaises(ModelError) as f:
            self.model.change_stock(self.nr, "ABGANG", 41, grund="Bruch")
        print(f"\n    -> Abgang 41 bei Bestand 40: {f.exception}")
        self.assertEqual(f.exception.code, "INSUFFICIENT_STOCK")
        self.assertEqual(self.bestand(), 40)

    def test_joghurt_40_minus_5_ergibt_35(self):
        p = self.model.change_stock(self.nr, "ABGANG", 5, grund="Regalbefüllung")
        print(f"\n    -> 40 - 5 = {p.bestand_text}")
        self.assertEqual(p.bestand, 35)

    def test_ungueltige_mengen_werden_abgelehnt(self):
        print()
        for menge in (0, -3, "abc", "", 1.5):
            with self.subTest(menge=menge), self.assertRaises(ModelError) as f:
                self.model.change_stock(self.nr, "ZUGANG", menge, mhd=in_tagen(3))
            self.assertEqual(f.exception.code, "INVALID_QUANTITY")
            print(f"    -> Menge {menge!r}: {f.exception.meldung}")
        self.assertEqual(self.bestand(), 40)

    def test_zugang_ohne_oder_mit_altem_mhd_wird_abgelehnt(self):
        with self.assertRaises(ModelError):
            self.model.change_stock(self.nr, "ZUGANG", 5)
        with self.assertRaises(ModelError):
            self.model.change_stock(self.nr, "ZUGANG", 5, mhd=date.today() - timedelta(days=1))
        self.assertEqual(self.bestand(), 40)

    def test_mhd_heute_und_deutsches_format_sind_erlaubt(self):
        self.model.change_stock(self.nr, "ZUGANG", 1, mhd=date.today())
        self.model.change_stock(self.nr, "ZUGANG", 1, mhd=in_tagen(3).strftime("%d.%m.%Y"))
        self.assertEqual(self.bestand(), 42)

    def test_abgang_ohne_gueltigen_grund_wird_abgelehnt(self):
        with self.assertRaises(ModelError):
            self.model.change_stock(self.nr, "ABGANG", 1, grund="Einfach so")
        self.assertEqual(self.bestand(), 40)

    def test_unbekannte_buchungsart(self):
        with self.assertRaises(ModelError):
            self.model.change_stock(self.nr, "UMBUCHUNG", 1)

    def test_deaktiviertes_produkt_kann_nicht_gebucht_werden(self):
        self.model.change_stock(self.nr, "ABGANG", 40, grund="Bruch")
        self.model.remove_product(self.nr)
        with self.assertRaises(ModelError) as f:
            self.model.change_stock(self.nr, "ZUGANG", 1, mhd=in_tagen(3))
        self.assertEqual(f.exception.code, "PRODUCT_INACTIVE")

    def test_jede_buchung_wird_protokolliert(self):
        self.model.change_stock(self.nr, "ABGANG", 5, grund="Bruch")
        buchungen = self.model.load_bookings(self.nr)
        print()
        for b in buchungen:
            print(f"    -> {b.art} {b.menge} ({b.grund})")
        self.assertEqual([(b.art, b.menge) for b in buchungen], [("ABGANG", 5), ("ZUGANG", 40)])


class TestFefo(unittest.TestCase):

    def test_frueheste_charge_wird_zuerst_geleert(self):
        model = neues_model(self)
        nr = model.add_product(joghurt_daten()).artikel_nr
        model.change_stock(nr, "ZUGANG", 10, mhd=in_tagen(20))  # spät
        model.change_stock(nr, "ZUGANG", 10, mhd=in_tagen(5))   # früh

        model.change_stock(nr, "ABGANG", 15, grund="Verkauf")

        chargen = model.load_batches(nr)
        print(f"\n    -> Übrige Charge: MHD {chargen[0].mhd}, Rest {chargen[0].restmenge} Stk")
        self.assertEqual(len(chargen), 1)                    # frühe Charge ist leer
        self.assertEqual(chargen[0].mhd, in_tagen(20).isoformat())
        self.assertEqual(chargen[0].restmenge, 5)


class TestKilogramm(unittest.TestCase):

    def test_kommazahlen_in_kg(self):
        model = neues_model(self)
        nr = model.add_product(joghurt_daten(bezeichnung="Bergkäse", kategorie="Käse",
                                             einheit="kg", preis_cent=1990,
                                             mindestbestand="0,5")).artikel_nr
        p = model.change_stock(nr, "ZUGANG", "1,25", mhd=in_tagen(30))
        print(f"\n    -> Eingabe 1,25 kg, gespeichert {p.bestand} g, Anzeige {p.bestand_text}")
        self.assertEqual(p.bestand, 1250)
        self.assertEqual(p.bestand_text, "1,25 kg")
        self.assertEqual(p.mindestbestand, 500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
