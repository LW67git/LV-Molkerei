# Molkerei – Lagerverwaltung

Eine Python-Anwendung zur Verwaltung von Produkten und Lagerbeständen in einer Molkereiabteilung. Das Projekt wurde im Rahmen des Schulprojekts der **4BHWII** entwickelt.

Die Anwendung ermöglicht die Verwaltung von Molkereiprodukten, die Übersicht über Lagerbestände sowie die Durchführung von Lagerbewegungen.

**Technologien:** Python, PySide6 und SQLite  
**Architektur:** Model-View-Controller (MVC)

**Projektteam:**
- **Luca Wendt** – Model
- **Max Pechlaner** – View
- **Frederic Hammermüller** – Controller und Projektleitung

---

## Voraussetzungen

Für die Ausführung des Projekts werden folgende Komponenten benötigt:

1. **Python 3.10 oder neuer**  
   Download: https://www.python.org/downloads/

   Bei der Installation unter Windows sollte die Option `Add python.exe to PATH` aktiviert werden.

2. **PySide6 und weitere Abhängigkeiten**

   Im Projektordner ein Terminal öffnen und folgenden Befehl ausführen:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. **SQLite**

   SQLite ist bereits in Python integriert und muss nicht separat installiert werden.

---

## Installation und Start

Nach der Installation der benötigten Abhängigkeiten kann das Programm gestartet werden.

Im Terminal des Projektordners folgenden Befehl ausführen:

```powershell
python main.py
```

Alternativ kann die Datei `main.py` in Visual Studio Code geöffnet und über den Play-Button gestartet werden.

### Anmeldung

Beim ersten Start wird automatisch ein Benutzerkonto angelegt, sofern noch kein Konto vorhanden ist.

| Benutzername | Passwort |
|---|---|
| admin | admin |

---

## Beispieldaten und Datenbank

Beim Start überprüft das Programm, ob die Datenbank bereits Produkte enthält.

Ist die Datenbank leer, werden automatisch **15 Molkereiprodukte** als Beispieldaten angelegt. Drei dieser Produkte liegen unter ihrem jeweiligen Mindestbestand.

Alle Daten werden in der SQLite-Datenbank `molkerei.db` gespeichert.

Wird diese Datei gelöscht, erstellt das Programm beim nächsten Start eine neue Datenbank und lädt erneut die Beispieldaten.

---

## Projektstruktur

Das Projekt ist nach dem **MVC-Architekturmuster** aufgebaut. Dadurch werden die Benutzeroberfläche, die Steuerungslogik und die Datenverarbeitung voneinander getrennt.

| Ordner / Datei | Beschreibung |
|---|---|
| `main.py` | Einstiegspunkt des Programms. Erstellt Model, Controller und View und verbindet die einzelnen Komponenten. |
| `model/` | Enthält das Model mit Datenbankzugriff, fachlichen Regeln, Lieferantenverwaltung, Benutzerverwaltung und Auswertungen. |
| `model/tests/` | Enthält die Tests für das Model. |
| `model/docs/model.md` | Dokumentiert die Schnittstelle des Models. |
| `controller/` | Enthält die Controller für Login und Lagerverwaltung sowie die benötigten Schnittstellen zur View. |
| `controller/test_controller.py` | Enthält die Tests für den Controller. |
| `view/` | Enthält die grafische Benutzeroberfläche mit Login-Fenster, Hauptfenster und Navigation. |
| `view/layout.json` | Enthält die Konfiguration des Oberflächenlayouts. |
| `view/style.css` | Definiert das visuelle Erscheinungsbild der Benutzeroberfläche. |
| `docs/design.md` | Dokumentiert die Architektur, das Datenmodell, die Schnittstellen, Abläufe und Entwurfsmuster. |
| `requirements.txt` | Enthält die benötigten Python-Abhängigkeiten. |

---

## MVC-Architektur

Die Anwendung verwendet das Model-View-Controller-Prinzip. Die einzelnen Komponenten übernehmen dabei unterschiedliche Aufgaben:

- **Model:** Verwaltet die Daten, greift auf die SQLite-Datenbank zu und enthält die fachlichen Regeln.
- **View:** Stellt die grafische Benutzeroberfläche bereit. Sie nimmt Benutzereingaben entgegen und zeigt Daten sowie Rückmeldungen an.
- **Controller:** Vermittelt zwischen Model und View. Er verarbeitet Benutzereingaben und steuert die entsprechenden Aktionen.

Durch diese Aufteilung bleiben die einzelnen Programmteile voneinander getrennt und können unabhängig voneinander weiterentwickelt werden.

---

## Tests

Zur Überprüfung der Anwendung stehen Tests für Model und Controller zur Verfügung.

Die Tests können über folgende Befehle im Projektverzeichnis ausgeführt werden:

**Model-Tests:**

```powershell
python model/run_tests.py
```

**Controller-Tests:**

```powershell
python controller/test_controller.py
```

Einzelne Testdateien können alternativ direkt in Visual Studio Code über den Play-Button gestartet werden.

---

## Bekannte Einschränkungen

Aktuell bestehen folgende Einschränkungen:

- Es gibt nur ein Benutzerkonto ohne unterschiedliche Benutzerrollen und Berechtigungen.
- Lieferanten sind derzeit nicht direkt mit Produkten verknüpft.
- Nach jeder Änderung wird die aktuell geöffnete Seite neu aufgebaut.

---

## Projektziel

Ziel des Projekts ist die Entwicklung einer übersichtlichen und benutzerfreundlichen Lagerverwaltung für eine Molkereiabteilung. Die Anwendung soll die Verwaltung von Produkten und Lagerbeständen erleichtern und eine schnelle Übersicht über wichtige Lagerinformationen ermöglichen.
