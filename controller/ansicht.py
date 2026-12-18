from __future__ import annotations

from typing import Protocol

from model import Lieferant, Produkt, Warenkorb

class Ansicht(Protocol):
    """Defines the basic methods for a view."""

    def fehler_anzeigen(self, meldung: str, feld: str | None = None, /) -> None:
        """Shows an error message.

        Args:
            meldung (str): The error text.
            feld (str): The field with the error.
        """
        ...

class LagerAnsicht(Ansicht, Protocol):
    """Defines the methods for the warehouse view."""

    def nachricht_anzeigen(self, meldung: str, /) -> None:
        """Shows a normal message.

        Args:
            meldung (str): The text to show.
        """
        ...

    def produkte_anzeigen(self,produkte: list[Produkt],kennzahlen: dict[str, int],kritisch: list[Produkt],nicht_verfuegbar: list[Produkt],/,) -> None:
        """Shows the warehouse products.

        Args:
            produkte (list[Produkt]): The product list.
            kennzahlen (dict[str, int]): Important warehouse numbers.
            kritisch (list[Produkt]): Products with low stock.
            nicht_verfuegbar (list[Produkt]): Products without stock.
        """
        ...

    def suchergebnis_anzeigen(self, produkte: list[Produkt], /) -> None:
        """Shows the product search result.

        Args:
            produkte (list[Produkt]): The found products.
        """
        ...

    def lieferanten_anzeigen(self, lieferanten: list[Lieferant], /) -> None:
        """Shows the supplier list.

        Args:
            lieferanten (list[Lieferant]): The suppliers to show.
        """
        ...

    def warenkorb_anzeigen(self, warenkorb: Warenkorb, /) -> None:
        """Shows the current shopping cart.

        Args:
            warenkorb (Warenkorb): The current cart.
        """
        ...
