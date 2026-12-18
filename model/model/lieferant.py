import re
from dataclasses import dataclass

from .fehler import ModelError, MISSING_FIELD, INVALID_DATA

LIEFERANT_FELDER = ("name", "ort", "status", "adresse", "telefon", "email")
LIEFERANT_STATUS = ("Aktiv", "Inaktiv")
EMAIL_MUSTER = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TELEFON_MUSTER = re.compile(r"^\+?\d[\d ]{4,24}$")


@dataclass
class Lieferant:
    lieferant_nr: str
    name: str
    ort: str
    status: str
    adresse: str
    telefon: str
    email: str

    @property
    def aktiv(self):
        return self.status == "Aktiv"


def pruefe_lieferant(daten, nur_geaenderte=False):
    """Prüft Lieferantendaten und gibt die bereinigten Felder zurück."""
    werte = {}
    for feld in LIEFERANT_FELDER:
        if feld not in daten and nur_geaenderte:
            continue
        wert = str(daten.get(feld) or "").strip()
        if not wert:
            raise ModelError(MISSING_FIELD, f"Pflichtfeld fehlt: {feld}", feld)
        werte[feld] = wert

    if "status" in werte and werte["status"] not in LIEFERANT_STATUS:
        raise ModelError(INVALID_DATA, "Status muss Aktiv oder Inaktiv sein.", "status")
    if "telefon" in werte and not TELEFON_MUSTER.match(werte["telefon"]):
        raise ModelError(INVALID_DATA,
                         "Die Telefonnummer darf nur Ziffern, Leerzeichen und ein + am Anfang enthalten.",
                         "telefon")
    if "email" in werte and not EMAIL_MUSTER.match(werte["email"]):
        raise ModelError(INVALID_DATA, "Die E-Mail-Adresse ist ungültig.", "email")
    if "name" in werte and len(werte["name"]) > 60:
        raise ModelError(INVALID_DATA, "Der Name darf höchstens 60 Zeichen lang sein.", "name")
    return werte
