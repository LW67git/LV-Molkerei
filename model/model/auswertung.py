from abc import ABC, abstractmethod

from .einheiten import betrag_in_cent


class AuswertungsStrategie(ABC):
    """Basisklasse für Auswertungen."""

    name = "Auswertung"

    @abstractmethod
    def auswerten(self, produkte):
        """Wertet die übergebenen Produkte aus."""
        raise NotImplementedError


class MindestbestandStrategie(AuswertungsStrategie):
    """Produkte unter Mindestbestand."""

    name = "Unter Mindestbestand"

    def auswerten(self, produkte):
        zu_wenig = [p for p in produkte if p.unter_mindestbestand and not p.nicht_verfuegbar]
        return sorted(zu_wenig, key=lambda p: p.fehlmenge, reverse=True)


class NichtVerfuegbarStrategie(AuswertungsStrategie):
    """Produkte ohne Bestand."""

    name = "Nicht verfügbar"

    def auswerten(self, produkte):
        return [p for p in produkte if p.nicht_verfuegbar]


class WarenwertStrategie(AuswertungsStrategie):
    """Gesamter Lagerwert in Cent."""

    name = "Warenwert"

    def auswerten(self, produkte):
        return sum(betrag_in_cent(p.bestand, p.preis_cent, p.einheit) for p in produkte)


class KategorieStrategie(AuswertungsStrategie):
    """Anzahl, Warenwert und Fehlbestände je Kategorie."""

    name = "Übersicht je Kategorie"

    def auswerten(self, produkte):
        ergebnis = {}
        for p in produkte:
            zeile = ergebnis.setdefault(
                p.kategorie, {"anzahl": 0, "warenwert_cent": 0, "unter_mindestbestand": 0}
            )
            zeile["anzahl"] += 1
            zeile["warenwert_cent"] += betrag_in_cent(p.bestand, p.preis_cent, p.einheit)
            if p.unter_mindestbestand:
                zeile["unter_mindestbestand"] += 1
        return ergebnis


class UebersichtStrategie(AuswertungsStrategie):
    """Kennzahlen für die Startseite."""

    name = "Übersicht"

    def auswerten(self, produkte):
        nicht_verfuegbar = sum(1 for p in produkte if p.nicht_verfuegbar)
        unter = sum(1 for p in produkte if p.unter_mindestbestand and not p.nicht_verfuegbar)
        return {
            "artikel": len(produkte),
            "kategorien": len({p.kategorie for p in produkte}),
            "ausreichend": len(produkte) - unter - nicht_verfuegbar,
            "unter_mindestbestand": unter,
            "nicht_verfuegbar": nicht_verfuegbar,
        }
