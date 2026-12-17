from abc import ABC, abstractmethod

PRODUKT_ANGELEGT = "produkt_angelegt"
PRODUKT_GEAENDERT = "produkt_geaendert"
PRODUKT_ENTFERNT = "produkt_entfernt"
BESTAND_GEAENDERT = "bestand_geaendert"
VERKAUF_ABGESCHLOSSEN = "verkauf_abgeschlossen"
WARENKORB_GEAENDERT = "warenkorb_geaendert"
LIEFERANT_ANGELEGT = "lieferant_angelegt"
LIEFERANT_GEAENDERT = "lieferant_geaendert"
LIEFERANT_ENTFERNT = "lieferant_entfernt"


class Beobachter(ABC):
    """Basisklasse für Beobachter."""

    @abstractmethod
    def aktualisieren(self, ereignis, daten):
        """Wird nach jeder Änderung im Model aufgerufen."""


class Beobachtbar:
    """Verwaltet und benachrichtigt Beobachter."""

    def __init__(self):
        self._beobachter = []

    def anmelden(self, beobachter):
        if beobachter not in self._beobachter:
            self._beobachter.append(beobachter)

    def abmelden(self, beobachter):
        if beobachter in self._beobachter:
            self._beobachter.remove(beobachter)

    def _benachrichtigen(self, ereignis, daten=None):
        for beobachter in list(self._beobachter):
            beobachter.aktualisieren(ereignis, daten)
