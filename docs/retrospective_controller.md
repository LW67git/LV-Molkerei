# Retrospektive Controller

**Autor:** Hammermüller Frederic
**Datum:** 17.12.2026

### Zuständigkeit

Hauptverantwortung für den MVC-Bereich Controller. Der Controller übersetzt Benutzereingaben in Model-Aufrufe, verarbeitet Fehler und aktualisiert die View. Er hält keine eigene Datenhaltung und führt keine Datenbankabfragen selbst aus.

### Umgesetzte Bausteine

- `ansicht.py`: Protokolle `Ansicht` und `LagerAnsicht` als View-Verträge
- `lager_controller.py`: `LagerController` mit Produkt-, Bestands-, Lieferanten- und Verkaufsfunktionen
- `login_controller.py`: `LoginController` für das erste Benutzerkonto und die Anmeldung
- `test_controller.py`: automatisierte Tests mit `:memory:`-Datenbank und `FakeView`

## Entwurfsmuster und Schnittstellen

### Beobachter-Muster

`LagerController` erbt von `Beobachter`. Im Konstruktor meldet er sich mit `_model.anmelden(self)` am Model an. Nach einer Änderung ruft das Model `aktualisieren(ereignis, daten)` auf. Produkt- und Lieferantenereignisse laden die betroffenen Listen neu, `warenkorb_geaendert` aktualisiert nur den Warenkorb. Mit `beenden()` meldet sich der Controller wieder ab.

### Abweichung zur Planung

Die Spezifikation sah `Controller.transfer_data(action, data)` mit den Fehlerfällen `UNKNOWN_ACTION` und `INVALID_DATA` vor. Umgesetzt wurden stattdessen eigene Methoden je Anwendungsfall, etwa `produkt_anlegen(daten)`, die `True` oder `False` zurückgeben.

### Begründung und Auswirkungen

- **Warum wurde die Schnittstelle geändert?**
  Die Vorgabe war leider zu ungenau und sah vor, verschiedene Fehler aufzuwerfen. Stattdessen wurde es auf einen Bool-Wert geändert, um die Schnittstelle einfacher zu gestalten.

- **Auswirkung auf Testbarkeit, Verständlichkeit und Änderbarkeit:**
  Die Schnittstelle `transfer_data` zu ändern hat dazu beigetragen, dass das Programm gelaufen ist. (Es gab sehr viele Compabilty Probleme, die gewissermaßen einige Änderungen erzwungen haben.)

## Lernfortschritt

### Was ich gelernt habe

Erstens, es wurde die praxische Umsetzung von den GoF Muster erlernt. Anschließend mit Technik und Musterwahlen, war es en konkreter Ansatz etwas zu Programmieren. Zudem habe ich auch gelernt mehrmals etwas Funktionierendes umzuarbeiten, sodass es mit fremden Skripts zusammenarbeitet. Letzendlich habe ich wahrscheinlich auch gelernt mehr Geduld beim Programmieren zu haben, anschließend mit einer höheren angeschwellten Toleranzgrenze für Fehler und langsame Mitarbeiter.

### Was ich heute anders machen würde

Zuallererst würde ich ein gesamtes (seperates) Dokument erstellen, wo alle Design, Schnittstellen, Varliablentabellen, Musterwahl, Classennamen, etc. drinnenstehen und in ein Sharefile oder ähnliches publizieren. Dies würde dazu dienen, dass sich jeder auskennt, was wie programmiert werden muss, dass man weniger umprogrammieren muss und Kommunikationsfehler vermeiden kann. Zudem würde ich die Fertigstellung eines Projektes besser (bzw. früher) ansetzten, um "last minute Changes" zu vermeiden.
