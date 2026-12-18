import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import tempfile
import unittest

from model import LagerModel, MindestbestandStrategie, beispieldaten_laden
from tests.hilfen import joghurt_daten, in_tagen


class TestNeustart(unittest.TestCase):

    def setUp(self):
        self.ordner = tempfile.TemporaryDirectory()
        self.pfad = os.path.join(self.ordner.name, "test.db")

    def tearDown(self):
        self.ordner.cleanup()

    def test_fehlende_datenbank_wird_angelegt(self):
        model = LagerModel(self.pfad)
        model.close()
        self.assertTrue(os.path.exists(self.pfad))

    def test_produkte_und_bestaende_nach_neustart_unveraendert(self):
        model = LagerModel(self.pfad)
        nr = model.add_product(joghurt_daten()).artikel_nr
        model.change_stock(nr, "ZUGANG", 40, mhd=in_tagen(10))
        model.change_stock(nr, "ABGANG", 5, grund="Bruch")
        vorher = model.load_products()
        model.close()

        neu_gestartet = LagerModel(self.pfad)  # Neustart
        print(f"\n    -> Nach Neustart: {[(p.artikel_nr, p.bestand) for p in neu_gestartet.load_products()]}")
        self.assertEqual(neu_gestartet.load_products(), vorher)
        self.assertEqual(neu_gestartet.get_product(nr).bestand, 35)
        neu_gestartet.close()

    def test_beispieldaten_nur_bei_leerer_datenbank(self):
        model = LagerModel(self.pfad)
        self.assertTrue(beispieldaten_laden(model))
        print(f"\n    -> {len(model.load_products())} Produkte geladen, "
              f"{len(model.evaluate(MindestbestandStrategie()))} unter Mindestbestand")
        self.assertEqual(len(model.load_products()), 15)
        self.assertEqual(len(model.evaluate(MindestbestandStrategie())), 3)
        model.close()

        model = LagerModel(self.pfad)
        self.assertFalse(beispieldaten_laden(model))
        self.assertEqual(len(model.load_products()), 15)
        model.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
