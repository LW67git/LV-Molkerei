import sqlite3
from contextlib import contextmanager

from .fehler import ModelError, DB_ERROR, PRODUCT_NOT_FOUND

SCHEMA = """
CREATE TABLE IF NOT EXISTS produkt (
    artikel_nr     TEXT PRIMARY KEY,               -- Format MOL-0001
    bezeichnung    TEXT    NOT NULL,
    kategorie      TEXT    NOT NULL,
    preis_cent     INTEGER NOT NULL CHECK (preis_cent > 0),
    einheit        TEXT    NOT NULL CHECK (einheit IN ('Stk', 'kg', 'l')),
    gewicht_g      INTEGER CHECK (gewicht_g IS NULL OR gewicht_g > 0),
    mindestbestand INTEGER NOT NULL DEFAULT 0 CHECK (mindestbestand >= 0),
    ean            TEXT UNIQUE,
    aktiv          INTEGER NOT NULL DEFAULT 1 CHECK (aktiv IN (0, 1))
);

CREATE TABLE IF NOT EXISTS charge (
    charge_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    artikel_nr     TEXT    NOT NULL REFERENCES produkt(artikel_nr),
    mhd            TEXT    NOT NULL,               -- Datum JJJJ-MM-TT
    menge_eingang  INTEGER NOT NULL CHECK (menge_eingang > 0),
    restmenge      INTEGER NOT NULL CHECK (restmenge BETWEEN 0 AND menge_eingang),
    eingang_am     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS verkauf (
    verkauf_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    zeitpunkt      TEXT    NOT NULL,
    summe_cent     INTEGER NOT NULL CHECK (summe_cent > 0)
);

CREATE TABLE IF NOT EXISTS verkaufsposition (
    verkauf_id     INTEGER NOT NULL REFERENCES verkauf(verkauf_id),
    artikel_nr     TEXT    NOT NULL REFERENCES produkt(artikel_nr),
    menge          INTEGER NOT NULL CHECK (menge > 0),
    einzelpreis_cent INTEGER NOT NULL CHECK (einzelpreis_cent > 0),
    PRIMARY KEY (verkauf_id, artikel_nr)
);

CREATE TABLE IF NOT EXISTS buchung (
    buchung_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    artikel_nr     TEXT    NOT NULL REFERENCES produkt(artikel_nr),
    art            TEXT    NOT NULL CHECK (art IN ('ZUGANG', 'ABGANG')),
    menge          INTEGER NOT NULL CHECK (menge > 0),
    grund          TEXT,
    verkauf_id     INTEGER REFERENCES verkauf(verkauf_id),
    zeitpunkt      TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS lieferant (
    lieferant_nr   TEXT PRIMARY KEY,               -- Format LIF-0001
    name           TEXT NOT NULL,
    ort            TEXT NOT NULL,
    status         TEXT NOT NULL,
    adresse        TEXT NOT NULL,
    telefon        TEXT NOT NULL,
    email          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS benutzer (
    benutzername   TEXT PRIMARY KEY COLLATE NOCASE,
    passwort_salt  BLOB NOT NULL,
    passwort_hash  BLOB NOT NULL
);
"""


class SqliteTabelle:
    """Zugriff auf eine Tabelle."""

    def __init__(self, verbindung, tabelle, schluessel):
        self._db = verbindung
        self.tabelle = tabelle
        self.schluessel = schluessel

    def insert(self, daten):
        """Fügt einen Datensatz ein und gibt die ID zurück."""
        spalten = ", ".join(daten)
        platzhalter = ", ".join("?" for _ in daten)
        sql = f"INSERT INTO {self.tabelle} ({spalten}) VALUES ({platzhalter})"
        return self._db.execute(sql, tuple(daten.values())).lastrowid

    def update(self, identifier, daten):
        """Ändert einen Datensatz."""
        zuweisungen = ", ".join(f"{spalte} = ?" for spalte in daten)
        sql = f"UPDATE {self.tabelle} SET {zuweisungen} WHERE {self.schluessel} = ?"
        cursor = self._db.execute(sql, (*daten.values(), identifier))
        if cursor.rowcount == 0:
            raise ModelError(PRODUCT_NOT_FOUND, f"Datensatz {identifier} nicht gefunden.")

    def delete(self, identifier):
        sql = f"DELETE FROM {self.tabelle} WHERE {self.schluessel} = ?"
        cursor = self._db.execute(sql, (identifier,))
        if cursor.rowcount == 0:
            raise ModelError(PRODUCT_NOT_FOUND, f"Datensatz {identifier} nicht gefunden.")

    def select(self, identifier):
        """Lädt einen Datensatz oder None."""
        sql = f"SELECT * FROM {self.tabelle} WHERE {self.schluessel} = ?"
        zeile = self._db.execute(sql, (identifier,)).fetchone()
        return dict(zeile) if zeile else None

    def select_all(self):
        sql = f"SELECT * FROM {self.tabelle} ORDER BY {self.schluessel}"
        return [dict(z) for z in self._db.execute(sql)]

    def select_where(self, sortierung=None, **bedingungen):
        """Lädt alle Datensätze, die den Bedingungen entsprechen."""
        sql = f"SELECT * FROM {self.tabelle}"
        if bedingungen:
            sql += " WHERE " + " AND ".join(f"{spalte} = ?" for spalte in bedingungen)
        sql += f" ORDER BY {sortierung or self.schluessel}"
        return [dict(z) for z in self._db.execute(sql, tuple(bedingungen.values()))]


class Datenbank:
    """Verbindung zur SQLite-Datenbank."""

    def __init__(self, pfad="molkerei.db"):
        try:
            self._verbindung = sqlite3.connect(pfad)
            self._verbindung.row_factory = sqlite3.Row
            self._verbindung.execute("PRAGMA foreign_keys = ON")
            self._verbindung.executescript(SCHEMA)
        except sqlite3.Error as e:
            raise ModelError(DB_ERROR, f"Datenbank konnte nicht geöffnet werden: {e}")

        self.produkte = SqliteTabelle(self._verbindung, "produkt", "artikel_nr")
        self.chargen = SqliteTabelle(self._verbindung, "charge", "charge_id")
        self.buchungen = SqliteTabelle(self._verbindung, "buchung", "buchung_id")
        self.verkaeufe = SqliteTabelle(self._verbindung, "verkauf", "verkauf_id")
        self.verkaufspositionen = SqliteTabelle(self._verbindung, "verkaufsposition", "verkauf_id")
        self.lieferanten = SqliteTabelle(self._verbindung, "lieferant", "lieferant_nr")
        self.benutzer = SqliteTabelle(self._verbindung, "benutzer", "benutzername")

    @contextmanager
    def transaktion(self):
        """Speichert alles gemeinsam oder nichts."""
        try:
            with self._verbindung:
                yield
        except sqlite3.Error as e:
            raise ModelError(DB_ERROR, f"Speichern fehlgeschlagen: {e}")

    def bestand(self, artikel_nr):
        """Summe der Restmengen aller Chargen."""
        sql = "SELECT COALESCE(SUM(restmenge), 0) FROM charge WHERE artikel_nr = ?"
        return self._verbindung.execute(sql, (artikel_nr,)).fetchone()[0]

    def hoechste_artikel_nr(self):
        sql = "SELECT MAX(artikel_nr) FROM produkt WHERE artikel_nr LIKE 'MOL-%'"
        return self._verbindung.execute(sql).fetchone()[0]

    def hoechste_lieferant_nr(self):
        sql = "SELECT MAX(lieferant_nr) FROM lieferant WHERE lieferant_nr LIKE 'LIF-%'"
        return self._verbindung.execute(sql).fetchone()[0]

    def schliessen(self):
        self._verbindung.close()
