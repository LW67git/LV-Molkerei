from dataclasses import dataclass

from .einheiten import basis_zu_text, basis_zu_zahl, cent_zu_text, cent_zu_zahl

KATEGORIEN = ("Milch", "Joghurt", "Käse", "Butter", "Rahm und Obers", "Topfen")


@dataclass
class Produkt:
    artikel_nr: str
    bezeichnung: str
    kategorie: str
    preis_cent: int        # pro Einheit
    einheit: str
    mindestbestand: int    # in Basiseinheit
    bestand: int = 0       # in Basiseinheit
    gewicht_g: int | None = None
    ean: str | None = None
    aktiv: bool = True

    @property
    def unter_mindestbestand(self):
        return self.bestand < self.mindestbestand

    @property
    def nicht_verfuegbar(self):
        return self.bestand == 0

    @property
    def status(self):
        """Leer (Bestand 0), Kritisch (unter Mindestbestand) oder OK."""
        if self.nicht_verfuegbar:
            return "Leer"
        if self.unter_mindestbestand:
            return "Kritisch"
        return "OK"

    @property
    def fehlmenge(self):
        """Menge, die bis zum Mindestbestand fehlt."""
        return max(0, self.mindestbestand - self.bestand)

    @property
    def preis_text(self):
        return cent_zu_text(self.preis_cent)

    @property
    def bestand_text(self):
        return basis_zu_text(self.bestand, self.einheit)

    @property
    def mindestbestand_text(self):
        return basis_zu_text(self.mindestbestand, self.einheit)

    @property
    def fehlmenge_text(self):
        return basis_zu_text(self.fehlmenge, self.einheit)

    @property
    def preis_zahl(self):
        """Preis ohne Währung, z. B. "1,49" (für Eingabefelder)."""
        return cent_zu_zahl(self.preis_cent)

    @property
    def mindestbestand_zahl(self):
        """Mindestbestand ohne Einheit, z. B. "2,5" (für Eingabefelder)."""
        return basis_zu_zahl(self.mindestbestand, self.einheit)


@dataclass
class Charge:
    """Lieferung mit eigenem MHD."""
    charge_id: int
    artikel_nr: str
    mhd: str
    menge_eingang: int
    restmenge: int
    eingang_am: str


@dataclass
class Buchung:
    """Eintrag im Buchungsprotokoll."""
    buchung_id: int
    artikel_nr: str
    art: str
    menge: int
    grund: str
    verkauf_id: int
    zeitpunkt: str
