import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from model import Beobachter, ModelError
from tests.hilfen import neues_model, joghurt_daten, in_tagen


class TestVerkauf(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)
        self.milch = self.model.add_product(joghurt_daten(bezeichnung="Vollmilch", kategorie="Milch",
                                                          preis_cent=129)).artikel_nr
        self.kaese = self.model.add_product(joghurt_daten(bezeichnung="Bergkäse", kategorie="Käse",
                                                          einheit="kg", preis_cent=1990)).artikel_nr
        self.model.change_stock(self.milch, "ZUGANG", 10, mhd=in_tagen(5))
        self.model.change_stock(self.kaese, "ZUGANG", 2, mhd=in_tagen(30))

    def test_2_mal_vollmilch_zu_1_29_ergibt_2_58(self):
        self.model.add_to_cart(self.milch, 2)
        print(f"\n    -> 2 x 1,29 € = {self.model.warenkorb.summe_text}")
        self.assertEqual(self.model.warenkorb.summe_cent, 258)
        self.assertEqual(self.model.warenkorb.summe_text, "2,58 €")

    def test_preisaenderung_wird_im_warenkorb_uebernommen(self):
        self.model.add_to_cart(self.milch, 2)
        self.model.update_product(self.milch, {"preis_cent": 149})
        self.assertEqual(self.model.warenkorb.positionen[0].produkt.preis_text, "1,49 €")
        self.assertEqual(self.model.warenkorb.summe_text, "2,98 €")

    def test_kilogramm_position(self):
        self.model.add_to_cart(self.kaese, "0,5")
        self.assertEqual(self.model.warenkorb.summe_cent, 995)

    def test_verkauf_vermindert_bestand_und_wird_gespeichert(self):
        self.model.add_to_cart(self.milch, 3)
        self.model.add_to_cart(self.kaese, "0,25")
        verkauf_id = self.model.complete_sale()
        print(f"\n    -> Verkauf {verkauf_id}: Milch {self.model.get_product(self.milch).bestand_text}, "
              f"Käse {self.model.get_product(self.kaese).bestand_text}")

        self.assertEqual(self.model.get_product(self.milch).bestand, 7)
        self.assertEqual(self.model.get_product(self.kaese).bestand, 1750)
        self.assertTrue(self.model.warenkorb.ist_leer)
        abgaenge = self.model.load_bookings(art="ABGANG")
        self.assertEqual({b.verkauf_id for b in abgaenge}, {verkauf_id})

    def test_menge_aendern_und_entfernen(self):
        self.model.add_to_cart(self.milch, 2)
        self.model.update_cart(self.milch, 5)
        self.assertEqual(self.model.warenkorb.menge_von(self.milch), 5)
        self.model.remove_from_cart(self.milch)
        self.assertTrue(self.model.warenkorb.ist_leer)

    def test_leerer_warenkorb(self):
        with self.assertRaises(ModelError) as f:
            self.model.complete_sale()
        self.assertEqual(f.exception.code, "EMPTY_CART")

    def test_zu_viel_in_den_warenkorb(self):
        with self.assertRaises(ModelError) as f:
            self.model.add_to_cart(self.milch, 11)
        self.assertEqual(f.exception.code, "INSUFFICIENT_STOCK")

    def test_ungueltiger_verkauf_bucht_gar_nichts(self):
        self.model.add_to_cart(self.milch, 3)
        self.model.add_to_cart(self.kaese, 2)
        self.model.change_stock(self.kaese, "ABGANG", 1, grund="Abschrift MHD")

        with self.assertRaises(ModelError) as f:
            self.model.complete_sale()
        print(f"\n    -> {f.exception.meldung}")
        self.assertEqual(self.model.get_product(self.milch).bestand, 10)
        self.assertEqual(self.model.load_bookings(art="ABGANG")[0].grund, "Abschrift MHD")

    def test_abbrechen_veraendert_bestand_nicht(self):
        self.model.add_to_cart(self.milch, 3)
        self.model.cancel_sale()
        self.assertTrue(self.model.warenkorb.ist_leer)
        self.assertEqual(self.model.get_product(self.milch).bestand, 10)


class Protokoll(Beobachter):
    """Merkt sich alle Ereignisse."""

    def __init__(self):
        self.ereignisse = []

    def aktualisieren(self, ereignis, daten):
        self.ereignisse.append(ereignis)


class TestBeobachter(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)
        self.protokoll = Protokoll()
        self.model.anmelden(self.protokoll)

    def test_beobachter_wird_bei_aenderungen_informiert(self):
        nr = self.model.add_product(joghurt_daten()).artikel_nr
        self.model.change_stock(nr, "ZUGANG", 5, mhd=in_tagen(3))
        print(f"\n    -> Ereignisse: {self.protokoll.ereignisse}")
        self.assertEqual(self.protokoll.ereignisse, ["produkt_angelegt", "bestand_geaendert"])

    def test_bei_fehler_keine_benachrichtigung(self):
        nr = self.model.add_product(joghurt_daten()).artikel_nr
        self.protokoll.ereignisse.clear()
        with self.assertRaises(ModelError):
            self.model.change_stock(nr, "ABGANG", 1, grund="Bruch")
        self.assertEqual(self.protokoll.ereignisse, [])

    def test_abgemeldeter_beobachter_hoert_nichts_mehr(self):
        self.model.abmelden(self.protokoll)
        self.model.add_product(joghurt_daten())
        self.assertEqual(self.protokoll.ereignisse, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
