import os
import sys

# Projektordner zum Suchpfad hinzufügen (für den Play-Button)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta

from model import LagerModel


def neues_model(testfall):
    """Model mit leerer Datenbank im Arbeitsspeicher."""
    model = LagerModel(":memory:")
    testfall.addCleanup(model.close)
    return model


def in_tagen(tage):
    return date.today() + timedelta(days=tage)


def joghurt_daten(**aenderungen):
    daten = {"bezeichnung": "Naturjoghurt 500 g", "kategorie": "Joghurt",
             "preis_cent": 119, "einheit": "Stk", "mindestbestand": 10}
    daten.update(aenderungen)
    return daten
