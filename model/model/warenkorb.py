from dataclasses import dataclass

from .einheiten import basis_zu_text, betrag_in_cent, cent_zu_text
from .produkt import Produkt


@dataclass
class Position:
    produkt: Produkt
    menge: int

    @property
    def summe_cent(self):
        return betrag_in_cent(self.menge, self.produkt.preis_cent, self.produkt.einheit)

    @property
    def menge_text(self):
        return basis_zu_text(self.menge, self.produkt.einheit)

    @property
    def summe_text(self):
        return cent_zu_text(self.summe_cent)


class Warenkorb:
    def __init__(self):
        self._positionen = {}

    def setzen(self, produkt, menge):
        """Setzt die Menge eines Produkts."""
        self._positionen[produkt.artikel_nr] = Position(produkt, menge)

    def menge_von(self, artikel_nr):
        position = self._positionen.get(artikel_nr)
        return position.menge if position else 0

    def entfernen(self, artikel_nr):
        return self._positionen.pop(artikel_nr, None) is not None

    def leeren(self):
        self._positionen.clear()

    @property
    def positionen(self):
        return list(self._positionen.values())

    @property
    def ist_leer(self):
        return not self._positionen

    @property
    def summe_cent(self):
        return sum(p.summe_cent for p in self._positionen.values())

    @property
    def summe_text(self):
        return cent_zu_text(self.summe_cent)
