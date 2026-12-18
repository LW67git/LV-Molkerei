# Design – Molkerei-Lagerverwaltung

## 1. Überblick

Desktop-Lagerverwaltung für die Molkereiabteilung. Pflichtkern: Produkte verwalten, suchen und filtern,
Zu- und Abgänge buchen, dauerhaft speichern, Auswertung „Produkte unter Mindestbestand“.
Zusätzlich: Warenkorb und Verkauf, Lieferanten, Login.

| Bereich | Technik | Begründung |
|---|---|---|
| Sprache | Python 3.10+ | Vorgabe, gut lesbar |
| Oberfläche | PySide6 (Qt) | fertige Tabellen, Dialoge, Stylesheets (geplant war Tkinter, siehe 7) |
| Datenhaltung | SQLite (`sqlite3`) | dauerhaft, kein Server, Transaktionen |
| Tests | `unittest` | in Python enthalten |

## 2. Architektur (MVC)

| Schicht | Ordner / wichtige Dateien | Aufgabe | spricht mit |
|---|---|---|---|
| View | `view/view.py` (`WarehouseWindow`), `view/login_view.py` (`LoginWindow`), `layout.json`, `style.css` | Eingaben lesen, Daten anzeigen; rechnet nichts | nur mit ihrem Controller |
| Controller | `controller/lager_controller.py`, `login_controller.py`, `ansicht.py` (Protocols) | je Aktion eine Model-Methode aufrufen, `ModelError` abfangen, View steuern; keine fachlichen Regeln | Model (Aufruf), View (Anzeige-Methoden) |
| Model | `model/model/` | alle Regeln, Speichern, Auswertungen; kennt weder View noch Controller | SQLite; meldet Änderungen per Observer |

Dateien im Model: `lager_model.py` (`LagerModel`, einzige Klasse für den Controller), `datenbank.py` (nur hier
steht SQL, Transaktionen), `produkt.py` (`Produkt`, `Charge`, `Buchung`), `lieferant.py`, `benutzer.py`
(Passwort-Hash), `einheiten.py` (Stk/kg/l und Euro/Cent), `warenkorb.py`, `beobachter.py` (Observer),
`auswertung.py` (Strategy), `fehler.py` (`ModelError`), `beispieldaten.py` (15 Demo-Produkte).

`main.py` ist die einzige Stelle, die konkrete Klassen erzeugt und verbindet (`Application`): Model öffnen,
Standardbenutzer und Beispieldaten (nur bei leerer DB) anlegen, Login → Hauptfenster → Abmelden.

## 3. Datenmodell

Mengen werden als ganze Zahl in der Basiseinheit gespeichert (Stück, Gramm, Milliliter), Preise in Cent.
So entstehen keine Rundungsfehler. Der Bestand wird nicht gespeichert, sondern aus den Restmengen der
Chargen berechnet (`Datenbank.bestand()`).

| Tabelle | Wichtige Felder und Regeln | Beziehung |
|---|---|---|
| `produkt` | `artikel_nr` PK (`MOL-0001`), `bezeichnung` (1–60 Zeichen), `kategorie`, `preis_cent` (> 0), `einheit` (`Stk`/`kg`/`l`), `mindestbestand` (≥ 0), `ean` (8/13 Ziffern, eindeutig), `aktiv` (0/1) | hat Chargen, Buchungen, Verkaufspositionen |
| `charge` | `charge_id` PK, `artikel_nr` FK, `mhd`, `menge_eingang` (> 0), `restmenge` | gehört zu Produkt |
| `buchung` | `buchung_id` PK, `artikel_nr` FK, `art` (`ZUGANG`/`ABGANG`), `menge` (> 0), `grund`, `verkauf_id` FK (optional) | gehört zu Produkt, evtl. Verkauf |
| `verkauf` | `verkauf_id` PK, `zeitpunkt`, `summe_cent` | hat Verkaufspositionen |
| `verkaufsposition` | (`verkauf_id`, `artikel_nr`) PK/FK, `menge`, `einzelpreis_cent` | verbindet Verkauf und Produkt |
| `lieferant` | `lieferant_nr` PK (`LIF-0001`), `name`, `ort`, `status`, `adresse`, `telefon`, `email` (alle Pflicht) | keine |
| `benutzer` | `benutzername` PK, `passwort_salt`, `passwort_hash` (PBKDF2-SHA256) | keine |

Regeln:

- **Zugang** braucht ein MHD (heute oder später) und legt eine Charge an.
- **Abgang** braucht einen Grund (`Verkauf`, `Regalbefüllung`, `Abschrift MHD`, `Bruch`, `Retoure`) und
  entnimmt zuerst aus der Charge mit dem frühesten MHD (FEFO). Negativer Bestand ist unmöglich.
- **Entfernen** = deaktivieren (`aktiv = 0`), nur ohne Bestand; die Historie bleibt.
- **Status** (`Produkt.status`): Bestand 0 → „Leer“, unter Mindestbestand → „Kritisch“, sonst „OK“.
- **Lieferanten:** gültige E-Mail, Telefon nur Ziffern, Leerzeichen und `+` am Anfang (`TELEFON_MUSTER`).
- Ein **Verkauf** wird in einer Transaktion gespeichert (`Datenbank.transaktion()`): alles oder nichts.
- Gibt es kein Konto, legt `ensure_default_admin()` beim Start `admin` / `admin` an.

## 4. Schnittstellen

### 4.1 Model (`LagerModel`)

Jede Regelverletzung wirft `ModelError(code, meldung, feld)`; dann wird nichts gespeichert und kein
Beobachter benachrichtigt. Datenbankfehler werden zurückgerollt und als `DB_ERROR` gemeldet.

| Methode | Rückgabe | Fehlercodes |
|---|---|---|
| `load_products()`, `get_product(nr)`, `search_products(term, group)` | `Produkt` / Liste | PRODUCT_NOT_FOUND, INVALID_FILTER |
| `add_product(daten)`, `update_product(nr, daten)`, `remove_product(nr)` | `Produkt` / – | MISSING_FIELD, DUPLICATE_ID, INVALID_PRICE, INVALID_DATA, PRODUCT_HAS_STOCK |
| `change_stock(nr, art, menge, mhd, grund)` | `Produkt` | INVALID_QUANTITY, INSUFFICIENT_STOCK, MISSING_FIELD, PRODUCT_INACTIVE |
| `evaluate(strategie)` | je nach Strategie | – |
| `load_suppliers()`, `add_supplier`, `update_supplier`, `remove_supplier` | `Lieferant` / Liste | MISSING_FIELD, INVALID_DATA, SUPPLIER_NOT_FOUND |
| `ensure_default_admin()`, `authenticate_user(name, pw)` | – / Name | INVALID_LOGIN |
| `add_to_cart`, `update_cart`, `remove_from_cart`, `cancel_sale`, `complete_sale()` | – / `verkauf_id` | INVALID_QUANTITY, INSUFFICIENT_STOCK, EMPTY_CART |
| `anmelden(beobachter)`, `abmelden(beobachter)` | – | – |

Beispiele (Bestand Naturjoghurt 40 Stk):

| Aufruf | Ergebnis |
|---|---|
| `change_stock("MOL-0001", "ABGANG", 40, grund="Bruch")` | Bestand 0 Stk, Status „Leer“ |
| `change_stock("MOL-0001", "ABGANG", 41, grund="Bruch")` | INSUFFICIENT_STOCK, Bestand bleibt 40 |
| `change_stock("MOL-0001", "ZUGANG", "abc", mhd="31.12.2030")` | INVALID_QUANTITY, Feld `menge` |

Details: `model/docs/model.md`.

### 4.2 Controller (`LoginController`, `LagerController`)

Jede Aktion gibt `True` (Erfolg) oder `False` (Fehler wurde angezeigt) zurück. Der Controller fängt nur
`ModelError` ab, damit Programmierfehler sichtbar bleiben.

| Controller-Methode | Model-Aufruf |
|---|---|
| `authentifizieren(name, pw)` | `authenticate_user` |
| `produkte_laden()` | `load_products`, `evaluate` mit Übersicht, Mindestbestand, NichtVerfügbar |
| `produkte_suchen(begriff, kategorie)` | `search_products` |
| `produkt_anlegen` / `produkt_bearbeiten` / `produkt_entfernen` | `add_product` / `update_product` / `remove_product` |
| `wareneingang(nr, menge, mhd)` / `warenausgang(nr, menge, grund)` | `change_stock` |
| `lieferant_anlegen` / `lieferant_bearbeiten` / `lieferant_entfernen` | `add_supplier` / `update_supplier` / `remove_supplier` |
| `warenkorb_hinzufuegen` / `_aendern` / `_entfernen` / `_leeren`, `verkauf_abschliessen` | Warenkorb-Methoden, `complete_sale` |

Beispiele `warenausgang` (Bestand 40 Stk):

| Aufruf | Anzeige |
|---|---|
| `warenausgang("MOL-0001", "5", "Bruch")` | „Warenausgang gebucht. Neuer Bestand: 35 Stk.“ |
| `warenausgang("MOL-0001", "500", "Bruch")` | Fehler „Nicht genug Bestand …“ |
| `warenausgang("MOL-0001", "abc", "Bruch")` | Fehler „Die Menge muss eine Zahl sein.“ |

### 4.3 View (`controller/ansicht.py`)

Die Protocols `Ansicht` und `LagerAnsicht` legen fest, was ein Fenster können muss. `WarehouseWindow`
erfüllt sie ohne Vererbung, in den Tests eine `FakeView`.

| Methode | Daten |
|---|---|
| `fehler_anzeigen(meldung, feld)` / `nachricht_anzeigen(meldung)` | Fehler- bzw. Erfolgstext |
| `produkte_anzeigen(produkte, kennzahlen, kritisch, nicht_verfuegbar)` | Produktliste und Auswertungsergebnisse |
| `suchergebnis_anzeigen(produkte)` | Treffer der Suche |
| `lieferanten_anzeigen(lieferanten)` | `list[Lieferant]` |
| `warenkorb_anzeigen(warenkorb)` | Positionen und Summe |

Die View liest nur fertige Texte (`preis_text`, `bestand_text`, `fehlmenge_text`, `status`).

Seiten in `view/view.py`: 0 Produktübersicht (5 Kennzahl-Kästchen, Suche, Tabelle), 1–3 Artikel
hinzufügen/bearbeiten/entfernen, 4–5 Wareneingang/-ausgang, 6 Lieferanten, 7 Unter Mindestbestand
(gelb), 8 Verkauf, 9 Nicht verfügbar (rot, in der Seitenleiste). Farben in `view/style.css`
(`statCardGelb`, `statCardRot`). Das Telefonfeld lässt per `QRegularExpressionValidator` nur Ziffern,
Leerzeichen und `+` zu; die eigentliche Prüfung macht das Model.

## 5. Zentraler Ablauf: Warenausgang

1. Der Mitarbeiter wählt Artikel, Menge (5) und Grund („Bruch“) und klickt „Warenausgang buchen“.
2. View → `LagerController.warenausgang("MOL-0001", "5", "Bruch")`.
3. Controller → `LagerModel.change_stock("MOL-0001", ABGANG, "5", grund="Bruch")`.
4. Das Model prüft: Produkt aktiv, Menge > 0, Grund gültig, Bestand ausreichend.
5. **Fehler:** `ModelError` → Controller ruft `fehler_anzeigen(meldung, "menge")`, gibt `False` zurück; nichts wird gespeichert.
6. **Erfolg:** Das Model reduziert in einer Transaktion die Chargen nach FEFO und speichert eine Buchung.
7. Das Model meldet `aktualisieren("bestand_geaendert", produkt)` an seine Beobachter.
8. Der Controller lädt Produkte und Auswertungen neu und ruft `produkte_anzeigen(...)` auf.
9. Der Controller zeigt die Erfolgsmeldung, gibt `True` zurück, die View wechselt zur Übersicht.

Andere Abläufe folgen demselben Schema. **Anmeldung:** `LoginWindow` → `authentifizieren()` →
`authenticate_user()`, danach öffnet `Application.hauptfenster_oeffnen()` das Hauptfenster.
**Verkauf:** Beim Hinzufügen wird der Bestand geprüft; `complete_sale()` speichert Verkauf, Positionen und
Abgänge in einer Transaktion. **Abmelden:** `LagerController.beenden()` meldet den Controller beim Model ab.

## 6. Entwurfsmuster

### 6.1 Observer

| | Planung (24.11.) | Umsetzung |
|---|---|---|
| Problem | Nach einer Bestandsänderung müssen Übersicht und Auswertung neu angezeigt werden. | Gleich, dazu Warenkorb und Lieferanten. |
| Rollen | LagerModel (Subjekt), Controller, Views als Beobachter | Subjekt `Beobachtbar` (`beobachter.py`), geerbt von `LagerModel`; Schnittstelle `Beobachter.aktualisieren(ereignis, daten)`; Beobachter `LagerController`. |
| Zusammenarbeit | Model meldet nach Änderung | Meldung erst nach erfolgreichem Speichern, bei Fehler keine (Test `test_bei_fehler_keine_benachrichtigung`). |
| Alternative | Controller lädt nach jeder Aktion selbst neu | – |

**Reflexion.** Vorteil: Das Model kennt die View nicht und ist ohne GUI testbar; das Neuladen steht an einer
Stelle statt in rund 15 Aktionen. Lieferanten und Warenkorb kamen später dazu und brauchten nur neue
Ereignisnamen. Nachteil: Der Ablauf ist indirekter und schwerer zu debuggen; nach einem Verkauf kommen zwei
Ereignisse, die Liste wird zweimal geladen; Beobachter müssen sich abmelden (`beenden()`). Die Alternative wäre
bei einem Fenster ähnlich kurz, man müsste aber in jeder Aktion an Kennzahlen, Listen und Warenkorb denken.
Fazit: bessere Änderbarkeit und Testbarkeit bei geringem Mehraufwand, wir würden es wieder so machen.

### 6.2 Strategy

| | Planung (24.11.) | Umsetzung |
|---|---|---|
| Problem | Verschiedene Auswertungen nötig. | Mindestbestand, nicht verfügbar, Warenwert, Kategorien, Kennzahlen. |
| Rollen | AuswertungsStrategie, Mindestbestand-, WarenwertStrategie, AuswertungsController | Schnittstelle `AuswertungsStrategie.auswerten(produkte)`; Strategien `MindestbestandStrategie`, `NichtVerfuegbarStrategie`, `WarenwertStrategie`, `KategorieStrategie`, `UebersichtStrategie`; Kontext `LagerModel.evaluate()`; Auswahl in `LagerController.produkte_laden()`. |
| Zusammenarbeit | Controller übergibt Produktdaten | Controller wählt nur die Strategie, das Model lädt die Daten. |
| Alternative | Eine Funktion mit if/else | – |

**Reflexion.** Vorteil: Jede Auswertung ist eine kleine Klasse, einzeln ohne Datenbank testbar
(`tests/test_auswertung.py`). `UebersichtStrategie` und `NichtVerfuegbarStrategie` kamen zuletzt dazu, ohne
`LagerModel` zu ändern. Die View zählt nichts mehr selbst. Nachteil: Fünf Klassen mit wenigen Zeilen (in Python
gingen auch Funktionen), und die Ergebnistypen sind unterschiedlich (Liste, Zahl, dict). Eine if/else-Funktion
wäre anfangs kürzer, wächst aber mit jeder Auswertung. Fazit: bessere Änderbarkeit und Testbarkeit, gut
verständlich, geringer Mehraufwand, wir würden es wieder so machen.

## 7. Abweichungen von der Planung

| Planung | Umsetzung | Grund |
|---|---|---|
| Tkinter | PySide6 | Tabellen, Dialoge, Stylesheets einfacher |
| Ein Controller mit `transfer_data(action, data)` | eine Methode je Aktion | typisiert, einzeln testbar |
| Product-, Stock-, AuswertungsController | zusammengefasst im `LagerController` | gleiche View, gleicher Observer |
| Lagerplatz | nicht umgesetzt | nicht im Pflichtkern |
| Preis im Controller in Cent umrechnen | Model nimmt Euro (`"1,49"`) | Rechnen gehört ins Model |

## 8. Bekannte Einschränkungen

- Nur ein Benutzerkonto ohne Rollen; weitere Konten nicht über die Oberfläche.
- Lieferanten sind nicht mit Produkten verknüpft.
- Nach jeder Änderung wird die Seite neu aufgebaut; Eingaben darauf gehen verloren.
- „Unter Mindestbestand“ sortiert nach Fehlmenge in der Basiseinheit; kg/l-Produkte stehen dadurch eher oben.

## 9. Tests

| Bereich | Ort | Anzahl |
|---|---|---|
| Model | `model/tests/` | 86 |
| Controller | `controller/test_controller.py` (`FakeView`, Model im Speicher) | 16 |

Start: `python model/run_tests.py` und `python controller/test_controller.py`.
