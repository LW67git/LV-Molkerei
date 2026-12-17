# Model – Lagerverwaltung Molkerei

Das Model enthält den fachlichen Zustand, alle fachlichen Regeln und die Datenhaltung.
Es kennt weder View noch Controller und ist komplett ohne GUI testbar.

## Dateien

| Datei | Aufgabe |
|---|---|
| `model/lager_model.py` | **LagerModel** – einzige Klasse, die der Controller aufruft |
| `model/datenbank.py` | SQLite: Tabellen anlegen, `SqliteTabelle` (insert/update/delete/select/select_all), Transaktionen. Nur hier steht SQL. |
| `model/produkt.py` | Datenklassen `Produkt`, `Charge`, `Buchung` (mit fertigen Anzeige-Texten) |
| `model/lieferant.py` | Datenklasse `Lieferant` und Prüfung der Lieferantendaten |
| `model/benutzer.py` | Prüfung von Benutzername/Passwort, Passwort-Hash (PBKDF2 mit Salt) |
| `model/einheiten.py` | Umrechnung Stk/kg/l ↔ Stück/Gramm/Milliliter, Preise in Cent |
| `model/beobachter.py` | GoF **Observer**: `Beobachter`, `Beobachtbar` |
| `model/auswertung.py` | GoF **Strategy**: `AuswertungsStrategie` + 4 Auswertungen |
| `model/warenkorb.py` | Warenkorb (optional), liegt nur im Speicher |
| `model/fehler.py` | `ModelError` mit `code`, `meldung`, `feld` |
| `model/beispieldaten.py` | 15 Demo-Produkte, 3 davon unter Mindestbestand |

## Schnittstelle für den Controller

```python
from model import LagerModel, ModelError, MindestbestandStrategie

model = LagerModel("molkerei.db")      # Datei wird bei Bedarf angelegt
```

| Methode | Rückgabe | Mögliche Fehlercodes |
|---|---|---|
| `load_products(nur_aktive=True)` | `list[Produkt]` | – |
| `get_product(artikel_nr)` | `Produkt` | PRODUCT_NOT_FOUND |
| `search_products(term="", group=None)` | `list[Produkt]` (leer bei keinem Treffer) | INVALID_FILTER |
| `add_product(daten)` | `Produkt` | MISSING_FIELD, DUPLICATE_ID, INVALID_PRICE, INVALID_DATA, INVALID_QUANTITY |
| `update_product(artikel_nr, daten)` | `Produkt` | wie oben + PRODUCT_NOT_FOUND |
| `remove_product(artikel_nr)` | – | PRODUCT_NOT_FOUND, PRODUCT_HAS_STOCK |
| `change_stock(artikel_nr, art, menge, mhd=None, grund=None)` | `Produkt` | INVALID_QUANTITY, INSUFFICIENT_STOCK, INVALID_DATA, MISSING_FIELD, PRODUCT_INACTIVE |
| `load_batches(artikel_nr)` | `list[Charge]` | – |
| `load_bookings(artikel_nr=None, art=None)` | `list[Buchung]` | – |
| `evaluate(strategie)` | je nach Strategie | – |
| `load_suppliers()` / `get_supplier(lieferant_nr)` | `list[Lieferant]` / `Lieferant` | SUPPLIER_NOT_FOUND |
| `add_supplier(daten)` | `Lieferant` (Nummer `LIF-0001`, … wird vergeben) | MISSING_FIELD, INVALID_DATA |
| `update_supplier(lieferant_nr, daten)` | `Lieferant` | wie oben + SUPPLIER_NOT_FOUND |
| `remove_supplier(lieferant_nr)` | – | SUPPLIER_NOT_FOUND |
| `has_users()` / `ensure_default_admin()` | `bool` / – | – |
| `create_initial_admin(benutzername, passwort)` | Benutzername | INVALID_DATA, USER_EXISTS |
| `authenticate_user(benutzername, passwort)` | Benutzername | INVALID_LOGIN |
| `add_to_cart(artikel_nr, menge)` / `update_cart(...)` / `remove_from_cart(artikel_nr)` / `cancel_sale()` | – | INVALID_QUANTITY, INSUFFICIENT_STOCK, PRODUCT_NOT_FOUND |
| `complete_sale()` | `verkauf_id` | EMPTY_CART, INSUFFICIENT_STOCK |
| `anmelden(beobachter)` / `abmelden(beobachter)` | – | – |

**`daten` für ein Produkt (dict):** `bezeichnung`, `kategorie`, `preis_cent`, `einheit` (Pflicht);
`artikel_nr`, `mindestbestand`, `gewicht_g`, `ean` (optional).
Statt `preis_cent` darf auch `preis` als Eurobetrag kommen (`"1,49"`), so wie er im Formular steht.

**`daten` für einen Lieferanten (dict):** `name`, `ort`, `status` (`Aktiv`/`Inaktiv`), `adresse`, `telefon`, `email` (alle Pflicht). Ohne `artikel_nr` vergibt das System `MOL-0001`, `MOL-0002`, …

**Mengen** übergibt der Controller immer in der Einheit des Produkts, als Zahl oder Text
(`5`, `"1,5"`). Das Model speichert sie als ganze Zahl in Stück, Gramm oder Milliliter.
Für die Anzeige gibt es `produkt.bestand_text`, `produkt.preis_text`, `produkt.fehlmenge_text` usw.,
für Eingabefelder `produkt.preis_zahl` (`"1,49"`) und `produkt.mindestbestand_zahl` (`"2,5"`).

**Fehler:** Jede fachliche Verletzung wirft `ModelError`. Der Controller zeigt `fehler.meldung` an
und kann über `fehler.feld` das betroffene Eingabefeld markieren. Bei einem Fehler wird nie etwas gespeichert.

## Fachliche Regeln (Auszug)

- Preis > 0 Cent, Bezeichnung 1–60 Zeichen, Kategorie aus `KATEGORIEN`, Einheit `Stk`/`kg`/`l`.
- Bestand wird nicht gespeichert, sondern aus den Restmengen der Chargen berechnet.
- **Zugang** braucht ein MHD (heute oder später) und legt eine neue Charge an.
- **Abgang** braucht einen Grund (`Verkauf`, `Regalbefüllung`, `Abschrift MHD`, `Bruch`, `Retoure`)
  und entnimmt zuerst aus der Charge mit dem frühesten MHD (**FEFO**). Kein negativer Bestand.
- Produkte mit Bestand können nicht entfernt werden. Entfernen = deaktivieren, damit die Historie bleibt.
- Ein Verkauf wird in einer einzigen Transaktion gespeichert: entweder alles oder nichts.
- Lieferanten: alle Felder Pflicht, gültige E-Mail, Status `Aktiv` oder `Inaktiv`.
- `ensure_default_admin()` legt den Standardbenutzer `admin` / `admin` an, wenn es noch kein Konto gibt.
  Neue Konten: Benutzername 3–32 Zeichen, Passwort mind. 4 Zeichen.
  Passwörter werden nur als Hash mit zufälligem Salt gespeichert, nie im Klartext.

## Entwurfsmuster

**Observer** (`beobachter.py`): `LagerModel` erbt von `Beobachtbar`. Nach jeder *erfolgreichen*
Änderung ruft es `aktualisieren(ereignis, daten)` bei allen angemeldeten Beobachtern auf.
Der Controller implementiert `Beobachter` und lässt die View neu zeichnen. Das Model kennt die View dadurch nicht.
Ereignisse: `produkt_angelegt`, `produkt_geaendert`, `produkt_entfernt`, `bestand_geaendert`,
`verkauf_abgeschlossen`, `warenkorb_geaendert`, `lieferant_angelegt`, `lieferant_geaendert`, `lieferant_entfernt`.

**Strategy** (`auswertung.py`): Jede Auswertung ist eine eigene Klasse mit `auswerten(produkte)`.
`LagerModel.evaluate(strategie)` (Kontext) lädt die gespeicherten Produkte und übergibt sie der Strategie.
Vorhanden: `MindestbestandStrategie`, `WarenwertStrategie`, `KategorieStrategie`, `UebersichtStrategie` (Kennzahlen für die Startseite).
Neue Auswertung = neue Klasse, ohne bestehenden Code zu ändern. Die Strategien sind ohne Datenbank testbar.

## Tests starten

```bash
python -m unittest discover -s tests -t .
```

83 Tests prüfen u. a.: Bestand 40, Abgang 40 erlaubt und Abgang 41 abgelehnt; Menge ≤ 0 und Text abgelehnt;
FEFO; Suche „milch“ findet Vollmilch und H-Milch, aber nicht Joghurt; Mindestbestand 10: Bestand 5 erscheint, Bestand 10 nicht;
2 × 1,29 € = 2,58 €; ungültiger Verkauf bucht nichts; Daten nach Neustart unverändert; Preis „1,499“ abgelehnt; Lieferant ohne E-Mail abgelehnt; falsches Passwort abgelehnt; Beispieldaten nur bei leerer DB.

Oder einfach `run_tests.py` (bzw. jede Testdatei) mit dem Play-Button starten.

Konsolen-Demo ohne GUI: `python demo_model.py`
