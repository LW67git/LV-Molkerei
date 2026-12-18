import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from model import (KategorieStrategie, MindestbestandStrategie, Produkt,
                   UebersichtStrategie, WarenwertStrategie)
from tests.hilfen import neues_model, joghurt_daten, in_tagen


def produkt(nr, bestand, mindest, preis=100, einheit="Stk", kategorie="Milch"):
    return Produkt(artikel_nr=nr, bezeichnung=nr, kategorie=kategorie, preis_cent=preis,
                   einheit=einheit, mindestbestand=mindest, bestand=bestand)


class TestUebersicht(unittest.TestCase):

    def test_kennzahlen(self):
        produkte = [produkt("A", 5, 10), produkt("B", 10, 10, kategorie="Käse"), produkt("C", 20, 10)]
        self.assertEqual(UebersichtStrategie().auswerten(produkte),
                         {"artikel": 3, "kategorien": 2, "ausreichend": 2, "unter_mindestbestand": 1})

    def test_fehlmenge_als_text(self):
        self.assertEqual(produkt("A", 1500, 2500, einheit="kg").fehlmenge_text, "1 kg")


class TestMindestbestand(unittest.TestCase):

    def test_bestand_5_bei_mindest_10_erscheint_bestand_10_nicht(self):
        produkte = [produkt("A", 5, 10), produkt("B", 10, 10), produkt("C", 20, 10)]
        ergebnis = MindestbestandStrategie().auswerten(produkte)
        print(f"\n    -> Unter Mindestbestand: {[p.artikel_nr for p in ergebnis]}")
        self.assertEqual([p.artikel_nr for p in ergebnis], ["A"])

    def test_sortiert_nach_fehlmenge(self):
        produkte = [produkt("A", 8, 10), produkt("B", 0, 10)]
        ergebnis = MindestbestandStrategie().auswerten(produkte)
        self.assertEqual([p.artikel_nr for p in ergebnis], ["B", "A"])

    def test_leere_liste(self):
        self.assertEqual(MindestbestandStrategie().auswerten([]), [])


class TestWarenwert(unittest.TestCase):

    def test_stueck_und_kilogramm(self):
        produkte = [produkt("Milch", 10, 0, preis=129),                  # 12,90 €
                    produkt("Käse", 1500, 0, preis=1990, einheit="kg")]  # 1,5 kg -> 29,85 €
        wert = WarenwertStrategie().auswerten(produkte)
        print(f"\n    -> Warenwert: {wert} Cent")
        self.assertEqual(wert, 1290 + 2985)

    def test_kein_bestand_kein_wert(self):
        self.assertEqual(WarenwertStrategie().auswerten([produkt("A", 0, 5)]), 0)


class TestKategorie(unittest.TestCase):

    def test_zusammenfassung(self):
        produkte = [produkt("A", 5, 10, kategorie="Milch"), produkt("B", 20, 10, kategorie="Milch"),
                    produkt("C", 1, 0, kategorie="Käse")]
        ergebnis = KategorieStrategie().auswerten(produkte)
        print()
        for kategorie, werte in ergebnis.items():
            print(f"    -> {kategorie}: {werte}")
        self.assertEqual(ergebnis["Milch"], {"anzahl": 2, "warenwert_cent": 2500,
                                             "unter_mindestbestand": 1})
        self.assertEqual(ergebnis["Käse"]["anzahl"], 1)


class TestAuswertungUeberModel(unittest.TestCase):

    def test_model_wertet_gespeicherte_daten_aus(self):
        model = neues_model(self)
        nr = model.add_product(joghurt_daten(mindestbestand=10)).artikel_nr
        model.change_stock(nr, "ZUGANG", 5, mhd=in_tagen(5))
        self.assertEqual(len(model.evaluate(MindestbestandStrategie())), 1)
        self.assertEqual(model.evaluate(WarenwertStrategie()), 5 * 119)


if __name__ == "__main__":
    unittest.main(verbosity=2)
