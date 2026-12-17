import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import tempfile
import unittest

from model.datenbank import Datenbank
from model.fehler import ModelError

MILCH = {"artikel_nr": "MOL-0001", "bezeichnung": "Vollmilch", "kategorie": "Milch",
         "preis_cent": 129, "einheit": "Stk", "mindestbestand": 10}


class TestDatenbank(unittest.TestCase):

    def setUp(self):
        self.db = Datenbank(":memory:")
        self.addCleanup(self.db.schliessen)

    def test_insert_und_select(self):
        with self.db.transaktion():
            self.db.produkte.insert(MILCH)
        self.assertEqual((self.db.produkte.select("MOL-0001") or {}).get("bezeichnung"), "Vollmilch")
        self.assertIsNone(self.db.produkte.select("MOL-0099"))

    def test_update_und_select_all(self):
        with self.db.transaktion():
            self.db.produkte.insert(MILCH)
            self.db.produkte.update("MOL-0001", {"preis_cent": 139})
        self.assertEqual([z["preis_cent"] for z in self.db.produkte.select_all()], [139])

    def test_update_unbekannt(self):
        with self.assertRaises(ModelError):
            self.db.produkte.update("MOL-0099", {"preis_cent": 1})

    def test_constraint_verletzung_wird_zu_db_error(self):
        with self.assertRaises(ModelError) as f:
            with self.db.transaktion():
                self.db.produkte.insert(dict(MILCH, preis_cent=0))
        print(f"\n    -> {f.exception}")
        self.assertEqual(f.exception.code, "DB_ERROR")

    def test_fehler_in_transaktion_rollt_alles_zurueck(self):
        with self.assertRaises(ModelError):
            with self.db.transaktion():
                self.db.produkte.insert(MILCH)
                self.db.produkte.insert(MILCH)  # doppelter Primärschlüssel
        self.assertEqual(self.db.produkte.select_all(), [])

    def test_bestand_ist_summe_der_chargen(self):
        with self.db.transaktion():
            self.db.produkte.insert(MILCH)
            for rest in (5, 7):
                self.db.chargen.insert({"artikel_nr": "MOL-0001", "mhd": "2099-01-01",
                                        "menge_eingang": 10, "restmenge": rest,
                                        "eingang_am": "2026-12-15 10:00:00"})
        print(f"\n    -> Bestand aus Chargen 5 + 7: {self.db.bestand('MOL-0001')}")
        self.assertEqual(self.db.bestand("MOL-0001"), 12)
        self.assertEqual(self.db.bestand("MOL-0099"), 0)


class TestDatei(unittest.TestCase):

    def test_daten_bleiben_nach_neuem_oeffnen_erhalten(self):
        with tempfile.TemporaryDirectory() as ordner:
            pfad = os.path.join(ordner, "test.db")
            db = Datenbank(pfad)          # Datei wird angelegt
            with db.transaktion():
                db.produkte.insert(MILCH)
            db.schliessen()

            db = Datenbank(pfad)          # "Neustart"
            self.assertEqual((db.produkte.select("MOL-0001") or {}).get("preis_cent"), 129)
            db.schliessen()


if __name__ == "__main__":
    from datenbank_anlegen import datenbank_befuellen
    datenbank_befuellen()
    unittest.main(verbosity=2)
