import os
import sys
import unittest
from datetime import date, timedelta

# Projekt- und Model-Ordner zum Suchpfad hinzufügen (für den Play-Button)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "LV_Molkerei-Model"))

from model import LagerModel, benutzer
from controller import LagerController, LoginController

MHD = (date.today() + timedelta(days=10)).strftime("%d.%m.%Y")
JOGHURT = {"artikel_nr": "", "bezeichnung": "Naturjoghurt", "kategorie": "Joghurt",
           "preis": "1,19", "einheit": "Stk", "mindestbestand": "10", "ean": ""}
BERGLAND = {"name": "Berglandmilch", "ort": "Wörgl", "status": "Aktiv",
            "adresse": "Bahnhofstraße 1", "telefon": "05332 123", "email": "info@bergland.at"}


class FakeView:
    """Merkt sich alles, was der Controller anzeigen lässt."""

    def __init__(self):
        self.fehler = []
        self.nachrichten = []
        self.produkte = []
        self.kennzahlen = {}
        self.kritisch = []
        self.treffer = None
        self.lieferanten = []
        self.warenkorb = None

    def fehler_anzeigen(self, meldung, feld=None):
        self.fehler.append((meldung, feld))

    def nachricht_anzeigen(self, meldung):
        self.nachrichten.append(meldung)

    def produkte_anzeigen(self, produkte, kennzahlen, kritisch):
        self.produkte, self.kennzahlen, self.kritisch = produkte, kennzahlen, kritisch

    def suchergebnis_anzeigen(self, produkte):
        self.treffer = produkte

    def lieferanten_anzeigen(self, lieferanten):
        self.lieferanten = lieferanten

    def warenkorb_anzeigen(self, warenkorb):
        self.warenkorb = warenkorb


class TestLagerController(unittest.TestCase):

    def setUp(self):
        self.model = LagerModel(":memory:")
        self.addCleanup(self.model.close)
        self.view = FakeView()
        self.controller = LagerController(self.model, self.view)

    def joghurt_mit_bestand(self, menge="40"):
        self.controller.produkt_anlegen(JOGHURT)
        self.controller.wareneingang("MOL-0001", menge, MHD)

    def test_produkt_anlegen_zeigt_meldung_und_neue_liste(self):
        self.assertTrue(self.controller.produkt_anlegen(JOGHURT))
        self.assertEqual(self.view.nachrichten, ["Naturjoghurt wurde als MOL-0001 angelegt."])
        self.assertEqual([p.artikel_nr for p in self.view.produkte], ["MOL-0001"])
        self.assertEqual(self.view.kennzahlen["unter_mindestbestand"], 1)

    def test_ungueltiger_preis_zeigt_fehler_und_legt_nichts_an(self):
        self.assertFalse(self.controller.produkt_anlegen({**JOGHURT, "preis": "abc"}))
        self.assertEqual(self.view.fehler, [("Der Preis muss eine Zahl sein.", "preis")])
        self.assertEqual(self.model.load_products(), [])

    def test_produkt_bearbeiten(self):
        self.controller.produkt_anlegen(JOGHURT)
        self.assertTrue(self.controller.produkt_bearbeiten("MOL-0001", {"preis": "1,29"}))
        self.assertEqual(self.view.produkte[0].preis_text, "1,29 €")

    def test_wareneingang_und_warenausgang(self):
        self.joghurt_mit_bestand("40")
        self.assertTrue(self.controller.warenausgang("MOL-0001", "40", "Bruch"))
        self.assertEqual(self.view.nachrichten[-1], "Warenausgang gebucht. Neuer Bestand: 0 Stk.")

    def test_zu_grosser_abgang_aendert_bestand_nicht(self):
        self.joghurt_mit_bestand("40")
        self.assertFalse(self.controller.warenausgang("MOL-0001", "41", "Bruch"))
        self.assertEqual(self.view.fehler[-1][1], "menge")
        self.assertEqual(self.view.produkte[0].bestand, 40)

    def test_menge_als_text_wird_abgelehnt(self):
        self.controller.produkt_anlegen(JOGHURT)
        self.assertFalse(self.controller.wareneingang("MOL-0001", "abc", MHD))
        self.assertEqual(self.view.fehler, [("Die Menge muss eine Zahl sein.", "menge")])

    def test_suche_zeigt_treffer(self):
        self.controller.produkt_anlegen(JOGHURT)
        self.controller.produkte_suchen("joghurt", "Joghurt")
        self.assertEqual([p.bezeichnung for p in self.view.treffer or []], ["Naturjoghurt"])
        self.controller.produkte_suchen("milch")
        self.assertEqual(self.view.treffer, [])

    def test_lieferant_anlegen_bearbeiten_loeschen(self):
        self.assertTrue(self.controller.lieferant_anlegen(BERGLAND))
        self.assertEqual([l.lieferant_nr for l in self.view.lieferanten], ["LIF-0001"])
        self.assertTrue(self.controller.lieferant_bearbeiten("LIF-0001", {**BERGLAND, "ort": "Wien"}))
        self.assertEqual(self.view.lieferanten[0].ort, "Wien")
        self.assertTrue(self.controller.lieferant_entfernen("LIF-0001"))
        self.assertEqual(self.view.lieferanten, [])

    def test_lieferant_ohne_email_zeigt_fehler(self):
        self.assertFalse(self.controller.lieferant_anlegen({**BERGLAND, "email": ""}))
        self.assertEqual(self.view.fehler, [("Pflichtfeld fehlt: email", "email")])

    def test_verkauf_bucht_bestand_ab(self):
        self.joghurt_mit_bestand("10")
        self.assertTrue(self.controller.warenkorb_hinzufuegen("MOL-0001", "3"))
        self.assertIsNotNone(self.view.warenkorb)
        self.assertEqual(self.model.warenkorb.summe_text, "3,57 €")
        self.assertTrue(self.controller.verkauf_abschliessen())
        self.assertEqual(self.view.nachrichten[-1], "Verkauf 1 wurde gespeichert.")
        self.assertEqual(self.view.produkte[0].bestand, 7)

    def test_preisaenderung_aktualisiert_warenkorb_anzeige(self):
        self.joghurt_mit_bestand("10")
        self.controller.warenkorb_hinzufuegen("MOL-0001", "2")
        self.controller.produkt_bearbeiten("MOL-0001", {"preis": "2,00"})
        self.assertIsNotNone(self.view.warenkorb)
        self.assertEqual(self.view.warenkorb.summe_text if self.view.warenkorb else "", "4,00 €")

    def test_leerer_warenkorb_kann_nicht_verkauft_werden(self):
        self.assertFalse(self.controller.verkauf_abschliessen())
        self.assertEqual(self.view.fehler[0][0], "Der Warenkorb ist leer.")

    def test_nach_beenden_keine_aktualisierung_mehr(self):
        self.controller.beenden()
        self.model.add_product({**JOGHURT})
        self.assertEqual(self.view.produkte, [])


class TestLoginController(unittest.TestCase):

    def setUp(self):
        alte_iterationen = benutzer.ITERATIONEN
        benutzer.ITERATIONEN = 1000
        self.addCleanup(setattr, benutzer, "ITERATIONEN", alte_iterationen)
        self.model = LagerModel(":memory:")
        self.addCleanup(self.model.close)
        self.view = FakeView()
        self.controller = LoginController(self.model, self.view)

    def test_erstes_konto_und_anmeldung(self):
        self.assertFalse(self.controller.benutzer_vorhanden())
        self.assertEqual(self.controller.erstes_benutzerkonto_anlegen("admin", "geheim12345"), "admin")
        self.assertEqual(self.controller.authentifizieren("admin", "geheim12345"), "admin")

    def test_falsches_passwort_zeigt_fehler(self):
        self.controller.erstes_benutzerkonto_anlegen("admin", "geheim12345")
        self.assertIsNone(self.controller.authentifizieren("admin", "falsch"))
        self.assertEqual(self.view.fehler, [("Benutzername oder Passwort ist falsch.", None)])

    def test_zu_kurzes_passwort_zeigt_fehler(self):
        self.assertIsNone(self.controller.erstes_benutzerkonto_anlegen("admin", "abc"))
        self.assertEqual(self.view.fehler[0][1], "passwort")


if __name__ == "__main__":
    unittest.main()
