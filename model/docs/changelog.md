# Model Changelog

## 08.12.2026
- Klassenstruktur des Models begonnen
- Grundgerüst der einzelnen Model-Bestandteile angelegt
- Aufgaben der einzelnen Klassen festgelegt
- Datenbankstruktur begonnen

## 09.12.2026
- Hauptklasse `LagerModel` angelegt
- Grundklasse `Produkt` hinzugefügt
- Erste Datenbankverbindung umgesetzt
- Benötigte Datenbanktabellen angelegt
- Grundlegende Datenbankoperationen (CRUD) umgesetzt
- Produkte anlegen, bearbeiten und löschen

## 11.12.2026
- Prüfung der Produktdaten umgesetzt
- Grundfunktionen der Bestandsverwaltung hinzugefügt
- Wareneingang und Warenausgang umgesetzt
- Chargenverwaltung mit Mindesthaltbarkeitsdatum (MHD) hinzugefügt
- Bestandsberechnung und Prüfung auf Mindestbestand umgesetzt
- Einheitenumrechnung für Stück, Kilogramm und Liter hinzugefügt

## 12.12.2026
- Produktsuche und Filter nach Kategorie hinzugefügt
- Warenkorb und Verkauf umgesetzt
- Datenbanktransaktionen für Verkäufe hinzugefügt
- Bestand wird nach abgeschlossenem Verkauf aktualisiert

## 14.12.2026
- Fehlerbehandlung mit `ModelError` hinzugefügt
- Observer-Muster ergänzt (Beobachter werden nach Änderungen benachrichtigt)
- Strategy-Muster für verschiedene Auswertungen hinzugefügt
- Auswertungen für Mindestbestand, Warenwert und Kategorien umgesetzt

## 15.12.2026
- Kernfunktionen des Models fertiggestellt
- Datenbankanbindung und Speicherung erweitert
- Beispielprodukte hinzugefügt
- Zusätzliche Prüfungen und Fehlerbehandlung umgesetzt
- Mit dem Testen der einzelnen Model-Bestandteile begonnen

## 16.12.2026
- Klassenstruktur abgeschlossen (AP #273)
- Datenbankintegration abgeschlossen (AP #275)
- Kernaufgaben laut Projektplan abgeschlossen (AP #283)
- Unit-Tests für das Model geschrieben und ausgeführt
- Beim Testen gefundene Fehler behoben
- Model für die Anbindung an Controller und View vorbereitet

## 17.12.2026
- Model mit Controller und View zusammengeführt
- Lieferantenverwaltung hinzugefügt (`Lieferant`)
- Benutzerverwaltung und Login mit Passwort-Hashing (PBKDF2) hinzugefügt
- Standardbenutzer `admin` wird automatisch angelegt, Mindestlänge des Passworts 4 Zeichen
- Preise im Warenkorb werden nach dem Bearbeiten eines Artikels aktualisiert
- Schnittstellenprobleme zwischen Model, Controller und View behoben
- Zusammenspiel von Model, Controller und View getestet

## 18.12.2026
- Importpfade in `main.py` an die Ordnerstruktur im Repository angepasst
- Beispieldaten werden beim ersten Start automatisch geladen, wenn die Datenbank leer ist
- Produktstatus „Leer“, „Kritisch“ und „OK“ hinzugefügt
- `NichtVerfuegbarStrategie` für Artikel ohne Bestand hinzugefügt
- Mindestbestand-Auswertung zählt Artikel ohne Bestand nicht mehr mit
- Prüfung der Telefonnummer beim Lieferanten (nur Ziffern, Leerzeichen und `+` am Anfang)
- Abschließende Tests der gesamten Anwendung durchgeführt
