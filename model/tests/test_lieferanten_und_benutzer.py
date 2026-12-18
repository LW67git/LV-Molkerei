import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tempfile
import unittest

from model import LagerModel, ModelError, benutzer
from model.fehler import INVALID_LOGIN, USER_EXISTS, SUPPLIER_NOT_FOUND, MISSING_FIELD
from tests.hilfen import neues_model

BERGLAND = {"name": "Berglandmilch", "ort": "Wörgl", "status": "Aktiv",
            "adresse": "Bahnhofstraße 1", "telefon": "05332 123", "email": "info@bergland.at"}


class TestLieferanten(unittest.TestCase):

    def setUp(self):
        self.model = neues_model(self)

    def test_anlegen_vergibt_nummer(self):
        lieferant = self.model.add_supplier(BERGLAND)
        print(f"\n    -> Angelegt: {lieferant.lieferant_nr} {lieferant.name}")
        self.assertEqual(lieferant.lieferant_nr, "LIF-0001")
        self.assertEqual(self.model.add_supplier(BERGLAND).lieferant_nr, "LIF-0002")

    def test_pflichtfeld_fehlt(self):
        with self.assertRaises(ModelError) as f:
            self.model.add_supplier({**BERGLAND, "ort": "  "})
        self.assertEqual(f.exception.code, MISSING_FIELD)
        self.assertEqual(f.exception.feld, "ort")
        self.assertEqual(self.model.load_suppliers(), [])

    def test_ungueltige_email_und_status(self):
        for falsch in ({"email": "kein-at-zeichen"}, {"status": "Vielleicht"}):
            with self.assertRaises(ModelError):
                self.model.add_supplier({**BERGLAND, **falsch})
        self.assertEqual(self.model.load_suppliers(), [])

    def test_bearbeiten_aendert_nur_uebergebene_felder(self):
        nr = self.model.add_supplier(BERGLAND).lieferant_nr
        lieferant = self.model.update_supplier(nr, {"ort": "Innsbruck", "status": "Inaktiv"})
        self.assertEqual(lieferant.ort, "Innsbruck")
        self.assertFalse(lieferant.aktiv)
        self.assertEqual(lieferant.name, "Berglandmilch")

    def test_entfernen_und_unbekannt(self):
        nr = self.model.add_supplier(BERGLAND).lieferant_nr
        self.model.remove_supplier(nr)
        self.assertEqual(self.model.load_suppliers(), [])
        with self.assertRaises(ModelError) as f:
            self.model.remove_supplier(nr)
        self.assertEqual(f.exception.code, SUPPLIER_NOT_FOUND)

    def test_beobachter_bekommt_ereignisse(self):
        ereignisse = []

        class Zuhoerer:
            def aktualisieren(self, ereignis, daten):
                ereignisse.append(ereignis)

        self.model.anmelden(Zuhoerer())
        nr = self.model.add_supplier(BERGLAND).lieferant_nr
        self.model.update_supplier(nr, {"ort": "Wien"})
        self.model.remove_supplier(nr)
        self.assertEqual(ereignisse, ["lieferant_angelegt", "lieferant_geaendert", "lieferant_entfernt"])


class TestBenutzer(unittest.TestCase):

    def setUp(self):
        alte_iterationen = benutzer.ITERATIONEN
        benutzer.ITERATIONEN = 1000  # Tests sollen schnell laufen
        self.addCleanup(setattr, benutzer, "ITERATIONEN", alte_iterationen)
        self.model = neues_model(self)

    def test_erstes_konto_und_anmeldung(self):
        self.assertFalse(self.model.has_users())
        self.model.create_initial_admin("lager.admin", "sicheres-passwort")
        self.assertTrue(self.model.has_users())
        self.assertEqual(self.model.authenticate_user("LAGER.ADMIN", "sicheres-passwort"), "lager.admin")

    def test_passwort_wird_nicht_im_klartext_gespeichert(self):
        self.model.create_initial_admin("lager.admin", "sicheres-passwort")
        zeile = self.model.db.benutzer.select("lager.admin")
        assert zeile is not None
        self.assertNotIn(b"sicheres-passwort", zeile["passwort_hash"])

    def test_falsches_passwort_und_unbekannter_benutzer(self):
        self.model.create_initial_admin("lager.admin", "sicheres-passwort")
        for name, passwort in (("lager.admin", "falsch"), ("niemand", "sicheres-passwort")):
            with self.assertRaises(ModelError) as f:
                self.model.authenticate_user(name, passwort)
            self.assertEqual(f.exception.code, INVALID_LOGIN)

    def test_zweites_admin_konto_abgelehnt(self):
        self.model.create_initial_admin("lager.admin", "sicheres-passwort")
        with self.assertRaises(ModelError) as f:
            self.model.create_initial_admin("zweiter", "anderes-passwort")
        self.assertEqual(f.exception.code, USER_EXISTS)

    def test_zu_kurzes_passwort_abgelehnt(self):
        with self.assertRaises(ModelError) as f:
            self.model.create_initial_admin("lager.admin", "abc")
        self.assertEqual(f.exception.feld, "passwort")
        self.assertFalse(self.model.has_users())

    def test_passwort_mit_4_zeichen_erlaubt(self):
        self.model.create_initial_admin("lager.admin", "1234")
        self.assertEqual(self.model.authenticate_user("lager.admin", "1234"), "lager.admin")

    def test_standardbenutzer_admin(self):
        self.model.ensure_default_admin()
        self.model.ensure_default_admin()  # zweiter Aufruf ändert nichts
        self.assertEqual(self.model.authenticate_user("admin", "admin"), "admin")
        self.assertEqual(len(self.model.db.benutzer.select_all()), 1)

    def test_kein_standardbenutzer_wenn_schon_konto_da(self):
        self.model.create_initial_admin("lager.admin", "sicheres-passwort")
        self.model.ensure_default_admin()
        with self.assertRaises(ModelError):
            self.model.authenticate_user("admin", "admin")

    def test_konto_und_lieferant_bleiben_nach_neustart(self):
        with tempfile.TemporaryDirectory() as ordner:
            pfad = os.path.join(ordner, "test.db")
            model = LagerModel(pfad)
            model.create_initial_admin("lager.admin", "sicheres-passwort")
            model.add_supplier(BERGLAND)
            model.close()

            model = LagerModel(pfad)
            self.addCleanup(model.close)
            self.assertEqual(model.authenticate_user("lager.admin", "sicheres-passwort"), "lager.admin")
            self.assertEqual(model.get_supplier("LIF-0001").name, "Berglandmilch")


if __name__ == "__main__":
    unittest.main()
