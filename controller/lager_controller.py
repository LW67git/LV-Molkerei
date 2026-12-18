from __future__ import annotations

from model import (ABGANG, ABGANGSGRUENDE, EINHEITEN, KATEGORIEN, LIEFERANT_STATUS, ZUGANG,Beobachter, LagerModel, MindestbestandStrategie, ModelError, NichtVerfuegbarStrategie, UebersichtStrategie,)

from .ansicht import LagerAnsicht

Formular = dict[str, str]

PRODUKT_EREIGNISSE = ("produkt_angelegt", "produkt_geaendert", "produkt_entfernt","bestand_geaendert", "verkauf_abgeschlossen",)
LIEFERANT_EREIGNISSE = ("lieferant_angelegt", "lieferant_geaendert", "lieferant_entfernt")


class LagerController(Beobachter):
    """Handles warehouse actions and updates the view.

    Args:
        model (LagerModel): The warehouse model.
        view (LagerAnsicht): The warehouse view.
    """

    def __init__(self, model: LagerModel, view: LagerAnsicht) -> None:
        self._model = model
        self._view = view
        self._model.anmelden(self)

    def beenden(self) -> None:
        """Removes the controller from model updates."""
        self._model.abmelden(self)

    # Observer: Model meldet eine Änderung
    def aktualisieren(self, ereignis, daten) -> None:
        """Updates the view after a model change.

        Args:
            ereignis: The name of the model event.
            daten: Extra data from the model event.
        """
        if ereignis in PRODUKT_EREIGNISSE:
            self.produkte_laden()
            self.warenkorb_anzeigen()
        elif ereignis in LIEFERANT_EREIGNISSE:
            self.lieferanten_laden()
        elif ereignis == "warenkorb_geaendert":
            self.warenkorb_anzeigen()

    # Auswahllisten für die Formulare
    def kategorien_laden(self) -> tuple[str, ...]:
        """Returns all product categories."""
        return KATEGORIEN

    def einheiten_laden(self) -> tuple[str, ...]:
        """Returns all stock units."""
        return EINHEITEN

    def abgangsgruende_laden(self) -> tuple[str, ...]:
        """Returns all stock removal reasons."""
        return ABGANGSGRUENDE

    def lieferant_status_laden(self) -> tuple[str, ...]:
        """Returns all supplier statuses."""
        return LIEFERANT_STATUS

    # Produkte
    def produkte_laden(self) -> None:
        """Shows products, statistics, and low-stock products."""
        self._view.produkte_anzeigen(
            self._model.load_products(),
            self._model.evaluate(UebersichtStrategie()),
            self._model.evaluate(MindestbestandStrategie()),
            self._model.evaluate(NichtVerfuegbarStrategie()),
        )

    def produkte_suchen(self, begriff: str, kategorie: str = "") -> None:
        """Searches for products and shows the result.

        Args:
            begriff (str): The text to search for.
            kategorie (str): The optional product category.
        """
        try:
            treffer = self._model.search_products(begriff, kategorie or None)
        except ModelError as fehler:
            self._fehler(fehler)
            return
        self._view.suchergebnis_anzeigen(treffer)

    def produkt_anlegen(self, daten: Formular) -> bool:
        """Creates a new product.

        Args:
            daten (Formular): The product form data.
        """
        try:
            produkt = self._model.add_product(daten)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"{produkt.bezeichnung} wurde als {produkt.artikel_nr} angelegt.")
        return True

    def produkt_bearbeiten(self, artikel_nr: str, daten: Formular) -> bool:
        """Updates an existing product.

        Args:
            artikel_nr (str): The product number.
            daten (Formular): The changed product data.
        """
        try:
            produkt = self._model.update_product(artikel_nr, daten)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"{produkt.bezeichnung} wurde gespeichert.")
        return True

    def produkt_entfernen(self, artikel_nr: str) -> bool:
        """Removes or deactivates a product.

        Args:
            artikel_nr (str): The product number.
        """
        try:
            self._model.remove_product(artikel_nr)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"{artikel_nr} wurde deaktiviert.")
        return True

    # Bestand
    def wareneingang(self, artikel_nr: str, menge: str, mhd: str) -> bool:
        """Adds stock to a product.

        Args:
            artikel_nr (str): The product number.
            menge (str): The incoming stock amount.
            mhd (str): The best-before date.
        """
        try:
            produkt = self._model.change_stock(artikel_nr, ZUGANG, menge, mhd=mhd)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"Wareneingang gebucht. Neuer Bestand: {produkt.bestand_text}.")
        return True

    def warenausgang(self, artikel_nr: str, menge: str, grund: str) -> bool:
        """Removes stock from a product.

        Args:
            artikel_nr (str): The product number.
            menge (str): The removed stock amount.
            grund (str): The reason for removing stock.
        """
        try:
            produkt = self._model.change_stock(artikel_nr, ABGANG, menge, grund=grund)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"Warenausgang gebucht. Neuer Bestand: {produkt.bestand_text}.")
        return True

    # Lieferanten
    def lieferanten_laden(self) -> None:
        """Loads and shows all suppliers."""
        self._view.lieferanten_anzeigen(self._model.load_suppliers())

    def lieferant_anlegen(self, daten: Formular) -> bool:
        """Creates a new supplier.

        Args:
            daten (Formular): The supplier form data.
        """
        try:
            lieferant = self._model.add_supplier(daten)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"{lieferant.name} wurde als {lieferant.lieferant_nr} angelegt.")
        return True

    def lieferant_bearbeiten(self, lieferant_nr: str, daten: Formular) -> bool:
        """Updates an existing supplier.

        Args:
            lieferant_nr (str): The supplier number.
            daten (Formular): The changed supplier data.
        """
        try:
            lieferant = self._model.update_supplier(lieferant_nr, daten)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"{lieferant.name} wurde gespeichert.")
        return True

    def lieferant_entfernen(self, lieferant_nr: str) -> bool:
        """Deletes a supplier.

        Args:
            lieferant_nr (str): The supplier number.
        """
        try:
            self._model.remove_supplier(lieferant_nr)
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"Lieferant {lieferant_nr} wurde gelöscht.")
        return True

    # Warenkorb und Verkauf
    def warenkorb_anzeigen(self) -> None:
        """Shows the current shopping cart."""
        self._view.warenkorb_anzeigen(self._model.warenkorb)

    def warenkorb_hinzufuegen(self, artikel_nr: str, menge: str) -> bool:
        """Adds a product to the shopping cart.

        Args:
            artikel_nr (str): The product number.
            menge (str): The number of items.
        """
        try:
            self._model.add_to_cart(artikel_nr, menge)
        except ModelError as fehler:
            return self._fehler(fehler)
        return True

    def warenkorb_aendern(self, artikel_nr: str, menge: str) -> bool:
        """Changes the quantity of a cart item.

        Args:
            artikel_nr (str): The product number.
            menge (str): The new number of items.
        """
        try:
            self._model.update_cart(artikel_nr, menge)
        except ModelError as fehler:
            return self._fehler(fehler)
        return True

    def warenkorb_entfernen(self, artikel_nr: str) -> bool:
        """Removes a product from the shopping cart.

        Args:
            artikel_nr (str): The product number.
        """
        try:
            self._model.remove_from_cart(artikel_nr)
        except ModelError as fehler:
            return self._fehler(fehler)
        return True

    def warenkorb_leeren(self) -> None:
        """Cancels the current sale."""
        self._model.cancel_sale()

    def verkauf_abschliessen(self) -> bool:
        """Completes the sale."""
        try:
            verkauf_id = self._model.complete_sale()
        except ModelError as fehler:
            return self._fehler(fehler)
        self._view.nachricht_anzeigen(f"Verkauf {verkauf_id} wurde gespeichert.")
        return True

    def _fehler(self, fehler: ModelError) -> bool:
        """Shows a model error and returns False.

        Args:
            fehler (ModelError): The error from the model.
        """
        self._view.fehler_anzeigen(fehler.meldung, fehler.feld)
        return False
