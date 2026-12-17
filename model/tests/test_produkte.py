import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from model import ModelError
from tests.hilfen import neues_model, joghurt_daten, in_tagen


class TestProduktAnlegen(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)

    def test_gueltiges_produkt_hat_bestand_0_und_erste_nummer(self):
        p = self.model.add_product(joghurt_daten())
        print(f"\n    -> Angelegt: {p.artikel_nr} {p.bezeichnung}, {p.preis_text}, Bestand {p.bestand_text}")
        self.assertEqual(p.artikel_nr, "MOL-0001")
        self.assertEqual(p.bestand, 0)
        self.assertEqual(p.preis_text, "1,19 €")

    def test_artikelnummern_werden_hochgezaehlt(self):
        self.model.add_product(joghurt_daten())
        p2 = self.model.add_product(joghurt_daten(bezeichnung="Joghurt 2"))
        self.assertEqual(p2.artikel_nr, "MOL-0002")

    def test_doppelte_artikelnummer_wird_abgelehnt(self):
        self.model.add_product(joghurt_daten(artikel_nr="MOL-0007"))
        with self.assertRaises(ModelError) as f:
            self.model.add_product(joghurt_daten(artikel_nr="MOL-0007"))
        print(f"\n    -> {f.exception}")
        self.assertEqual(f.exception.code, "DUPLICATE_ID")

    def test_leerer_name_wird_abgelehnt(self):
        with self.assertRaises(ModelError) as f:
            self.model.add_product(joghurt_daten(bezeichnung="  "))
        self.assertEqual(f.exception.code, "MISSING_FIELD")
        self.assertEqual(f.exception.feld, "bezeichnung")

    def test_preis_0_negativ_oder_text_wird_abgelehnt(self):
        print()
        for preis in (0, -50, "abc", "1,49"):
            with self.subTest(preis=preis), self.assertRaises(ModelError) as f:
                self.model.add_product(joghurt_daten(preis_cent=preis))
            self.assertEqual(f.exception.code, "INVALID_PRICE")
            print(f"    -> Preis {preis!r}: {f.exception.meldung}")

    def test_preis_1_cent_ist_erlaubt(self):
        self.assertEqual(self.model.add_product(joghurt_daten(preis_cent=1)).preis_cent, 1)

    def test_preis_in_euro_mit_komma(self):
        daten = joghurt_daten(preis="1,49")
        del daten["preis_cent"]
        self.assertEqual(self.model.add_product(daten).preis_cent, 149)

    def test_preis_in_euro_mit_3_nachkommastellen_abgelehnt(self):
        daten = joghurt_daten(preis="1,499")
        del daten["preis_cent"]
        with self.assertRaises(ModelError) as f:
            self.model.add_product(daten)
        self.assertEqual(f.exception.feld, "preis")

    def test_unbekannte_kategorie_und_einheit_werden_abgelehnt(self):
        with self.assertRaises(ModelError):
            self.model.add_product(joghurt_daten(kategorie="Brot"))
        with self.assertRaises(ModelError):
            self.model.add_product(joghurt_daten(einheit="Packung"))

    def test_negativer_mindestbestand_wird_abgelehnt(self):
        with self.assertRaises(ModelError) as f:
            self.model.add_product(joghurt_daten(mindestbestand=-1))
        self.assertEqual(f.exception.code, "INVALID_QUANTITY")

    def test_ean_muss_8_oder_13_ziffern_haben_und_eindeutig_sein(self):
        self.model.add_product(joghurt_daten(ean="9001234567890"))
        with self.assertRaises(ModelError):
            self.model.add_product(joghurt_daten(ean="12345"))
        with self.assertRaises(ModelError) as f:
            self.model.add_product(joghurt_daten(ean="9001234567890"))
        self.assertEqual(f.exception.code, "DUPLICATE_ID")

    def test_bei_fehler_wird_nichts_angelegt(self):
        with self.assertRaises(ModelError):
            self.model.add_product(joghurt_daten(preis_cent=0))
        self.assertEqual(self.model.load_products(), [])


class TestProduktBearbeitenUndEntfernen(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)
        self.nr = self.model.add_product(joghurt_daten()).artikel_nr

    def test_preis_aendern(self):
        p = self.model.update_product(self.nr, {"preis_cent": 129})
        self.assertEqual(p.preis_cent, 129)
        self.assertEqual(p.bezeichnung, "Naturjoghurt 500 g")

    def test_preis_in_euro_aendern(self):
        p = self.model.update_product(self.nr, {"preis": "2,5"})
        self.assertEqual(p.preis_text, "2,50 €")
        self.assertEqual(p.preis_zahl, "2,50")

    def test_artikelnummer_ist_nicht_aenderbar(self):
        with self.assertRaises(ModelError):
            self.model.update_product(self.nr, {"artikel_nr": "MOL-0099"})

    def test_einheit_nach_wareneingang_nicht_aenderbar(self):
        self.model.change_stock(self.nr, "ZUGANG", 5, mhd=in_tagen(5))
        with self.assertRaises(ModelError):
            self.model.update_product(self.nr, {"einheit": "kg"})

    def test_entfernen_ohne_bestand(self):
        self.model.remove_product(self.nr)
        self.assertEqual(self.model.load_products(), [])
        self.assertFalse(self.model.get_product(self.nr).aktiv)

    def test_entfernen_mit_bestand_wird_abgelehnt(self):
        self.model.change_stock(self.nr, "ZUGANG", 12, mhd=in_tagen(5))
        with self.assertRaises(ModelError) as f:
            self.model.remove_product(self.nr)
        print(f"\n    -> {f.exception.meldung}")
        self.assertEqual(f.exception.code, "PRODUCT_HAS_STOCK")
        self.assertEqual(self.model.get_product(self.nr).bestand, 12)

    def test_unbekanntes_produkt(self):
        with self.assertRaises(ModelError) as f:
            self.model.remove_product("MOL-9999")
        self.assertEqual(f.exception.code, "PRODUCT_NOT_FOUND")


class TestSuche(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)
        for name, kat in [("Vollmilch 1 l", "Milch"), ("H-Milch 1 l", "Milch"),
                          ("Naturjoghurt", "Joghurt")]:
            self.model.add_product(joghurt_daten(bezeichnung=name, kategorie=kat))

    def namen(self, produkte):
        return [p.bezeichnung for p in produkte]

    def test_suche_ignoriert_gross_kleinschreibung(self):
        print(f"\n    -> Suche 'milch': {self.namen(self.model.search_products('milch'))}")
        self.assertEqual(self.namen(self.model.search_products("milch")),
                         ["Vollmilch 1 l", "H-Milch 1 l"])

    def test_leerer_suchbegriff_liefert_alle(self):
        self.assertEqual(len(self.model.search_products("")), 3)

    def test_filter_nach_kategorie(self):
        self.assertEqual(self.namen(self.model.search_products("", "Joghurt")), ["Naturjoghurt"])

    def test_keine_treffer_ist_leere_liste(self):
        self.assertEqual(self.model.search_products("Käse"), [])

    def test_ungueltige_kategorie(self):
        with self.assertRaises(ModelError) as f:
            self.model.search_products("", "Brot")
        self.assertEqual(f.exception.code, "INVALID_FILTER")


if __name__ == "__main__":
    unittest.main(verbosity=2)
