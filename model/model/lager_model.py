import re
from datetime import date, datetime

from . import beobachter as ereignisse
from .beobachter import Beobachtbar
from .datenbank import Datenbank
from .benutzer import (
    STANDARD_BENUTZER, STANDARD_PASSWORT, passwort_hashen, passwort_stimmt, pruefe_zugangsdaten,
)
from .einheiten import (
    EINHEITEN, menge_zu_basis, preis_zu_cent, euro_zu_cent, basis_zu_text, betrag_in_cent,
)
from .fehler import (
    ModelError, MISSING_FIELD, DUPLICATE_ID, INVALID_DATA, INVALID_QUANTITY,
    INVALID_FILTER, PRODUCT_NOT_FOUND, PRODUCT_HAS_STOCK, PRODUCT_INACTIVE,
    INSUFFICIENT_STOCK, EMPTY_CART, SUPPLIER_NOT_FOUND, INVALID_LOGIN, USER_EXISTS,
)
from .lieferant import Lieferant, pruefe_lieferant
from .produkt import Produkt, Charge, Buchung, KATEGORIEN
from .warenkorb import Warenkorb

ZUGANG = "ZUGANG"
ABGANG = "ABGANG"
ABGANGSGRUENDE = ("Verkauf", "Regalbefüllung", "Abschrift MHD", "Bruch", "Retoure")

ARTIKEL_NR_MUSTER = re.compile(r"^MOL-\d{4}$")
EAN_MUSTER = re.compile(r"^(\d{8}|\d{13})$")


def _jetzt():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def _leer(wert):
    return wert is None or (isinstance(wert, str) and wert.strip() == "")


class LagerModel(Beobachtbar):

    def __init__(self, datenbank_pfad="molkerei.db"):
        super().__init__()
        self.db = Datenbank(datenbank_pfad)
        self.warenkorb = Warenkorb()

    # Produkte lesen
    def load_products(self, nur_aktive=True):
        """Lädt alle Produkte mit Bestand."""
        zeilen = self.db.produkte.select_all()
        produkte = [self._zu_produkt(z) for z in zeilen]
        return [p for p in produkte if p.aktiv] if nur_aktive else produkte

    def get_product(self, artikel_nr):
        zeile = self.db.produkte.select(artikel_nr)
        if zeile is None:
            raise ModelError(PRODUCT_NOT_FOUND, f"Produkt {artikel_nr} wurde nicht gefunden.")
        return self._zu_produkt(zeile)

    def search_products(self, term="", group=None):
        """Sucht nach Artikelnummer, Bezeichnung oder EAN."""
        if not _leer(group) and group not in KATEGORIEN:
            raise ModelError(INVALID_FILTER, f"Unbekannte Produktgruppe: {group}", "kategorie")

        suchtext = (term or "").strip().lower()
        treffer = []
        for p in self.load_products():
            passt_text = (suchtext in p.bezeichnung.lower()
                          or suchtext in p.artikel_nr.lower()
                          or suchtext in (p.ean or ""))
            passt_gruppe = _leer(group) or p.kategorie == group
            if passt_text and passt_gruppe:
                treffer.append(p)
        return treffer

    # Produkte anlegen, bearbeiten, entfernen
    def add_product(self, daten):
        """Legt ein neues Produkt an."""
        for feld in ("bezeichnung", "kategorie", "einheit"):
            if _leer(daten.get(feld)):
                raise ModelError(MISSING_FIELD, f"Pflichtfeld fehlt: {feld}", feld)
        if _leer(daten.get("preis_cent")) and _leer(daten.get("preis")):
            raise ModelError(MISSING_FIELD, "Pflichtfeld fehlt: preis", "preis")

        werte = self._pruefe_felder(daten, einheit=daten["einheit"])
        werte["artikel_nr"] = self._pruefe_oder_vergib_artikel_nr(daten.get("artikel_nr"))
        werte.setdefault("mindestbestand", 0)

        with self.db.transaktion():
            self.db.produkte.insert(werte)

        produkt = self.get_product(werte["artikel_nr"])
        self._benachrichtigen(ereignisse.PRODUKT_ANGELEGT, produkt)
        return produkt

    def update_product(self, artikel_nr, daten):
        """Ändert ein Produkt."""
        alt = self.get_product(artikel_nr)
        if "artikel_nr" in daten and daten["artikel_nr"] != artikel_nr:
            raise ModelError(INVALID_DATA, "Die Artikelnummer kann nicht geändert werden.", "artikel_nr")

        for feld in ("bezeichnung", "kategorie", "preis_cent", "einheit"):
            if feld in daten and _leer(daten[feld]):
                raise ModelError(MISSING_FIELD, f"Pflichtfeld darf nicht leer sein: {feld}", feld)

        neue_einheit = daten.get("einheit", alt.einheit)
        if neue_einheit != alt.einheit and self.db.chargen.select_where(artikel_nr=artikel_nr):
            raise ModelError(INVALID_DATA,
                             "Die Einheit kann nach dem ersten Wareneingang nicht mehr geändert werden.",
                             "einheit")

        werte = self._pruefe_felder(daten, einheit=neue_einheit, artikel_nr=artikel_nr)
        if werte:
            with self.db.transaktion():
                self.db.produkte.update(artikel_nr, werte)

        produkt = self.get_product(artikel_nr)
        if self.warenkorb.menge_von(artikel_nr):  # Warenkorb zeigt sonst noch den alten Preis
            self.warenkorb.setzen(produkt, self.warenkorb.menge_von(artikel_nr))
        self._benachrichtigen(ereignisse.PRODUKT_GEAENDERT, produkt)
        return produkt

    def remove_product(self, artikel_nr):
        """Deaktiviert ein Produkt ohne Bestand."""
        produkt = self.get_product(artikel_nr)
        if produkt.bestand > 0:
            raise ModelError(PRODUCT_HAS_STOCK,
                             f"{produkt.bezeichnung} hat noch {produkt.bestand_text} Bestand "
                             f"und kann nicht entfernt werden.")
        with self.db.transaktion():
            self.db.produkte.update(artikel_nr, {"aktiv": 0})
        self.warenkorb.entfernen(artikel_nr)
        self._benachrichtigen(ereignisse.PRODUKT_ENTFERNT, artikel_nr)

    # Bestand verändern
    def change_stock(self, artikel_nr, art, menge, mhd=None, grund=None):
        """Bucht einen Zugang oder Abgang."""
        produkt = self._aktives_produkt(artikel_nr)
        art = (art or "").strip().upper()
        basismenge = menge_zu_basis(menge, produkt.einheit)

        if art == ZUGANG:
            mhd_text = self._pruefe_mhd(mhd)
            with self.db.transaktion():
                self._zugang_buchen(artikel_nr, basismenge, mhd_text, grund)
        elif art == ABGANG:
            if grund not in ABGANGSGRUENDE:
                raise ModelError(INVALID_DATA,
                                 "Bitte einen Abgangsgrund wählen: " + ", ".join(ABGANGSGRUENDE),
                                 "grund")
            with self.db.transaktion():
                self._abgang_buchen(produkt, basismenge, grund)
        else:
            raise ModelError(INVALID_DATA, "Die Buchungsart muss ZUGANG oder ABGANG sein.", "art")

        produkt = self.get_product(artikel_nr)
        self._benachrichtigen(ereignisse.BESTAND_GEAENDERT, produkt)
        return produkt

    def load_batches(self, artikel_nr):
        """Chargen mit Restmenge, frühestes MHD zuerst."""
        zeilen = self.db.chargen.select_where(sortierung="mhd, charge_id", artikel_nr=artikel_nr)
        return [Charge(**z) for z in zeilen if z["restmenge"] > 0]

    def load_bookings(self, artikel_nr=None, art=None):
        """Buchungen, neueste zuerst."""
        filter_ = {}
        if artikel_nr:
            filter_["artikel_nr"] = artikel_nr
        if art:
            filter_["art"] = art.upper()
        zeilen = self.db.buchungen.select_where(sortierung="buchung_id DESC", **filter_)
        return [Buchung(**z) for z in zeilen]

    # Lieferanten
    def load_suppliers(self):
        """Lädt alle Lieferanten, sortiert nach Lieferantennummer."""
        return [Lieferant(**z) for z in self.db.lieferanten.select_all()]

    def get_supplier(self, lieferant_nr):
        zeile = self.db.lieferanten.select(lieferant_nr)
        if zeile is None:
            raise ModelError(SUPPLIER_NOT_FOUND, f"Lieferant {lieferant_nr} wurde nicht gefunden.")
        return Lieferant(**zeile)

    def add_supplier(self, daten):
        """Legt einen neuen Lieferanten an (Nummer wird vergeben)."""
        werte = pruefe_lieferant(daten)
        hoechste = self.db.hoechste_lieferant_nr()
        nummer = int(hoechste[4:]) + 1 if hoechste else 1
        werte["lieferant_nr"] = f"LIF-{nummer:04d}"

        with self.db.transaktion():
            self.db.lieferanten.insert(werte)

        lieferant = self.get_supplier(werte["lieferant_nr"])
        self._benachrichtigen(ereignisse.LIEFERANT_ANGELEGT, lieferant)
        return lieferant

    def update_supplier(self, lieferant_nr, daten):
        """Ändert die übergebenen Felder eines Lieferanten."""
        self.get_supplier(lieferant_nr)
        werte = pruefe_lieferant(daten, nur_geaenderte=True)
        if werte:
            with self.db.transaktion():
                self.db.lieferanten.update(lieferant_nr, werte)

        lieferant = self.get_supplier(lieferant_nr)
        self._benachrichtigen(ereignisse.LIEFERANT_GEAENDERT, lieferant)
        return lieferant

    def remove_supplier(self, lieferant_nr):
        self.get_supplier(lieferant_nr)
        with self.db.transaktion():
            self.db.lieferanten.delete(lieferant_nr)
        self._benachrichtigen(ereignisse.LIEFERANT_ENTFERNT, lieferant_nr)

    # Benutzer und Anmeldung
    def has_users(self):
        return bool(self.db.benutzer.select_all())

    def create_initial_admin(self, benutzername, passwort):
        """Legt beim ersten Start das Administratorkonto an."""
        benutzername = str(benutzername or "").strip()
        pruefe_zugangsdaten(benutzername, str(passwort or ""))
        if self.has_users():
            raise ModelError(USER_EXISTS, "Das Administratorkonto wurde bereits eingerichtet.")

        salt, hash_ = passwort_hashen(passwort)
        with self.db.transaktion():
            self.db.benutzer.insert({"benutzername": benutzername,
                                     "passwort_salt": salt, "passwort_hash": hash_})
        return benutzername

    def ensure_default_admin(self):
        """Legt den Standardbenutzer admin an, wenn es noch kein Konto gibt."""
        if not self.has_users():
            self.create_initial_admin(STANDARD_BENUTZER, STANDARD_PASSWORT)

    def authenticate_user(self, benutzername, passwort):
        """Prüft die Anmeldung und gibt den gespeicherten Benutzernamen zurück."""
        zeile = self.db.benutzer.select(str(benutzername or "").strip())
        if zeile is None or not passwort_stimmt(str(passwort or ""), zeile["passwort_salt"],
                                                zeile["passwort_hash"]):
            raise ModelError(INVALID_LOGIN, "Benutzername oder Passwort ist falsch.")
        return zeile["benutzername"]

    # Auswertung (Strategy)
    def evaluate(self, strategie):
        """Führt eine Auswertung aus."""
        return strategie.auswerten(self.load_products())

    # Warenkorb und Verkauf
    def add_to_cart(self, artikel_nr, menge):
        """Legt ein Produkt in den Warenkorb."""
        produkt = self._aktives_produkt(artikel_nr)
        neu = self.warenkorb.menge_von(artikel_nr) + menge_zu_basis(menge, produkt.einheit)
        self._pruefe_verfuegbar(produkt, neu)
        self.warenkorb.setzen(produkt, neu)
        self._benachrichtigen(ereignisse.WARENKORB_GEAENDERT, self.warenkorb)

    def update_cart(self, artikel_nr, menge):
        """Ändert die Menge im Warenkorb."""
        if self.warenkorb.menge_von(artikel_nr) == 0:
            raise ModelError(PRODUCT_NOT_FOUND, f"{artikel_nr} ist nicht im Warenkorb.")
        produkt = self._aktives_produkt(artikel_nr)
        neu = menge_zu_basis(menge, produkt.einheit)
        self._pruefe_verfuegbar(produkt, neu)
        self.warenkorb.setzen(produkt, neu)
        self._benachrichtigen(ereignisse.WARENKORB_GEAENDERT, self.warenkorb)

    def remove_from_cart(self, artikel_nr):
        if not self.warenkorb.entfernen(artikel_nr):
            raise ModelError(PRODUCT_NOT_FOUND, f"{artikel_nr} ist nicht im Warenkorb.")
        self._benachrichtigen(ereignisse.WARENKORB_GEAENDERT, self.warenkorb)

    def cancel_sale(self):
        """Leert den Warenkorb ohne Buchung."""
        self.warenkorb.leeren()
        self._benachrichtigen(ereignisse.WARENKORB_GEAENDERT, self.warenkorb)

    def complete_sale(self):
        """Schließt den Verkauf ab und gibt die verkauf_id zurück."""
        if self.warenkorb.ist_leer:
            raise ModelError(EMPTY_CART, "Der Warenkorb ist leer.")

        positionen = [(self._aktives_produkt(p.produkt.artikel_nr), p.menge)
                      for p in self.warenkorb.positionen]
        for produkt, menge in positionen:
            self._pruefe_verfuegbar(produkt, menge)

        summe = sum(betrag_in_cent(menge, produkt.preis_cent, produkt.einheit)
                    for produkt, menge in positionen)
        with self.db.transaktion():
            verkauf_id = self.db.verkaeufe.insert({"zeitpunkt": _jetzt(), "summe_cent": summe})
            for produkt, menge in positionen:
                self.db.verkaufspositionen.insert({
                    "verkauf_id": verkauf_id,
                    "artikel_nr": produkt.artikel_nr,
                    "menge": menge,
                    "einzelpreis_cent": produkt.preis_cent,
                })
                self._abgang_buchen(produkt, menge, "Verkauf", verkauf_id)

        self.warenkorb.leeren()
        self._benachrichtigen(ereignisse.VERKAUF_ABGESCHLOSSEN, verkauf_id)
        self._benachrichtigen(ereignisse.BESTAND_GEAENDERT, None)
        return verkauf_id

    def close(self):
        self.db.schliessen()

    # Interne Hilfsmethoden
    def _zu_produkt(self, zeile):
        """Macht aus einer Datenbankzeile ein Produkt."""
        zeile = dict(zeile)
        zeile["aktiv"] = bool(zeile["aktiv"])
        return Produkt(**zeile, bestand=self.db.bestand(zeile["artikel_nr"]))

    def _aktives_produkt(self, artikel_nr):
        produkt = self.get_product(artikel_nr)
        if not produkt.aktiv:
            raise ModelError(PRODUCT_INACTIVE,
                             f"{produkt.bezeichnung} ist deaktiviert und kann nicht gebucht werden.")
        return produkt

    def _pruefe_verfuegbar(self, produkt, basismenge):
        if basismenge > produkt.bestand:
            raise ModelError(INSUFFICIENT_STOCK,
                             f"Nicht genug Bestand von {produkt.bezeichnung}: "
                             f"verfügbar {produkt.bestand_text}, "
                             f"angefragt {basis_zu_text(basismenge, produkt.einheit)}.",
                             "menge")

    def _zugang_buchen(self, artikel_nr, basismenge, mhd, grund=None):
        jetzt = _jetzt()
        self.db.chargen.insert({
            "artikel_nr": artikel_nr, "mhd": mhd, "menge_eingang": basismenge,
            "restmenge": basismenge, "eingang_am": jetzt,
        })
        self.db.buchungen.insert({
            "artikel_nr": artikel_nr, "art": ZUGANG, "menge": basismenge,
            "grund": grund or "Wareneingang", "zeitpunkt": jetzt,
        })

    def _abgang_buchen(self, produkt, basismenge, grund, verkauf_id=None):
        """Bucht einen Abgang nach FEFO."""
        self._pruefe_verfuegbar(produkt, basismenge)

        offen = basismenge
        for charge in self.load_batches(produkt.artikel_nr):
            entnahme = min(offen, charge.restmenge)
            self.db.chargen.update(charge.charge_id, {"restmenge": charge.restmenge - entnahme})
            offen -= entnahme
            if offen == 0:
                break

        self.db.buchungen.insert({
            "artikel_nr": produkt.artikel_nr, "art": ABGANG, "menge": basismenge,
            "grund": grund, "verkauf_id": verkauf_id, "zeitpunkt": _jetzt(),
        })

    def _pruefe_mhd(self, mhd):
        """Prüft das MHD."""
        if _leer(mhd):
            raise ModelError(MISSING_FIELD, "Beim Wareneingang ist ein MHD Pflicht.", "mhd")
        if isinstance(mhd, date):
            datum = mhd
        else:
            datum = None
            for format_ in ("%Y-%m-%d", "%d.%m.%Y"):
                try:
                    datum = datetime.strptime(str(mhd).strip(), format_).date()
                    break
                except ValueError:
                    pass
            if datum is None:
                raise ModelError(INVALID_DATA, "Das MHD muss ein Datum sein (TT.MM.JJJJ).", "mhd")
        if datum < date.today():
            raise ModelError(INVALID_DATA, "Das MHD darf nicht in der Vergangenheit liegen.", "mhd")
        return datum.isoformat()

    def _pruefe_oder_vergib_artikel_nr(self, artikel_nr):
        if _leer(artikel_nr):
            hoechste = self.db.hoechste_artikel_nr()
            nummer = int(hoechste[4:]) + 1 if hoechste else 1
            return f"MOL-{nummer:04d}"

        artikel_nr = artikel_nr.strip().upper()
        if not ARTIKEL_NR_MUSTER.match(artikel_nr):
            raise ModelError(INVALID_DATA, "Artikelnummer muss das Format MOL-0001 haben.", "artikel_nr")
        if self.db.produkte.select(artikel_nr) is not None:
            raise ModelError(DUPLICATE_ID, f"Artikelnummer {artikel_nr} existiert bereits.", "artikel_nr")
        return artikel_nr

    def _pruefe_felder(self, daten, einheit, artikel_nr=None):
        """Prüft die übergebenen Produktfelder."""
        werte = {}

        if "einheit" in daten:
            if daten["einheit"] not in EINHEITEN:
                raise ModelError(INVALID_DATA, "Einheit muss Stk, kg oder l sein.", "einheit")
            werte["einheit"] = daten["einheit"]

        if "bezeichnung" in daten:
            name = str(daten["bezeichnung"]).strip()
            if not 1 <= len(name) <= 60:
                raise ModelError(INVALID_DATA, "Die Bezeichnung muss 1 bis 60 Zeichen lang sein.",
                                 "bezeichnung")
            werte["bezeichnung"] = name

        if "kategorie" in daten:
            if daten["kategorie"] not in KATEGORIEN:
                raise ModelError(INVALID_DATA,
                                 "Kategorie muss eine dieser sein: " + ", ".join(KATEGORIEN),
                                 "kategorie")
            werte["kategorie"] = daten["kategorie"]

        if "preis_cent" in daten:
            werte["preis_cent"] = preis_zu_cent(daten["preis_cent"])
        elif "preis" in daten:
            werte["preis_cent"] = euro_zu_cent(daten["preis"])

        if "mindestbestand" in daten:
            werte["mindestbestand"] = self._pruefe_mindestbestand(daten["mindestbestand"], einheit)

        if "gewicht_g" in daten:
            gewicht = daten["gewicht_g"]
            if _leer(gewicht):
                werte["gewicht_g"] = None
            elif str(gewicht).strip().isdigit() and int(gewicht) > 0:
                werte["gewicht_g"] = int(gewicht)
            else:
                raise ModelError(INVALID_DATA, "Das Gewicht muss eine ganze Zahl über 0 sein (Gramm).",
                                 "gewicht_g")

        if "ean" in daten:
            ean = None if _leer(daten["ean"]) else str(daten["ean"]).strip()
            if ean is not None:
                if not EAN_MUSTER.match(ean):
                    raise ModelError(INVALID_DATA, "Die EAN muss 8 oder 13 Ziffern haben.", "ean")
                for andere in self.db.produkte.select_where(ean=ean):
                    if andere["artikel_nr"] != artikel_nr:
                        raise ModelError(DUPLICATE_ID, f"Die EAN {ean} ist bereits vergeben.", "ean")
            werte["ean"] = ean

        return werte

    @staticmethod
    def _pruefe_mindestbestand(wert, einheit):
        """Prüft den Mindestbestand."""
        if _leer(wert):
            return 0
        try:
            return menge_zu_basis(wert, einheit, null_erlaubt=True)
        except ModelError as fehler:
            raise ModelError(INVALID_QUANTITY,
                             "Ungültiger Mindestbestand: " + fehler.meldung, "mindestbestand")
