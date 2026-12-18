# Retrospektive – View (Max Pechlaner)

## 1. Soll-Ist-Vergleich

| Geplantes Ziel | Tatsächlicher Stand im View-Bereich | Einschätzung |
|---|---|---|
| Grafische Oberfläche für die Lagerverwaltung | Ein Hauptfenster mit Navigation und verschiedenen Inhaltsseiten ist vorhanden. | Umgesetzt |
| Produktübersicht mit wichtigen Produktdaten | Produktübersicht mit Kennzahlen, Suchfeld, Kategorieauswahl und Tabelle ist vorhanden. | Im Code umgesetzt; einzelne angeforderte Tabellenspalten anhand der laufenden Anwendung prüfen |
| Artikel hinzufügen, bearbeiten und entfernen | Ein gemeinsamer Formularbereich für die drei Vorgänge ist implementiert. | Im Code vorhanden |
| Wareneingang und Warenausgang | Eigene Eingabeoberflächen für beide Vorgänge sind vorhanden. | Im Code vorhanden |
| Lieferanten verwalten | Lieferantenübersicht und Dialoge für Hinzufügen, Bearbeiten und Entfernen sind vorhanden. | Im Code vorhanden |
| Mindestbestand sichtbar machen | Eigene Mindestbestands- und Nicht-verfügbar-Ansichten sind vorhanden. | Im Code vorhanden |
| Verkauf und Warenkorb | Warenkorboberfläche mit Positionen und Bearbeitungsmöglichkeiten ist vorhanden. | Im Code vorhanden |
| Verständliche Rückmeldungen | Die View besitzt Methoden für Fehler- und Erfolgsmeldungen; das Login zeigt Eingabefehler an. | Im Code vorhanden; alle Fehlerfälle praktisch testen |
| Einheitliches Design | Zentrales Stylesheet und ausgelagerte Layout-Konfiguration werden verwendet. | Weitgehend umgesetzt |
| Tkinter laut ursprünglicher Technikwahl | Der tatsächliche Code verwendet PySide6. | Abweichung; Dokumentation angleichen |
| Automatische Aktualisierung nach Bestandsänderungen | Die View stellt Methoden zur Übernahme neuer Produkt-, Lieferanten- und Warenkorbdaten bereit. | Zusammenspiel mit Model und Controller gemeinsam testen |

Die Einschätzung „im Code vorhanden“ bedeutet, dass entsprechende Komponenten und Methoden im bereitgestellten Quellcode erkennbar sind. Sie ersetzt keinen vollständigen Funktionstest aller Akzeptanzkriterien.

## 2. Wesentliche Abweichungen

1. **Tkinter / PySide6:** In der ursprünglichen Technikwahl wird Tkinter genannt. Die tatsächliche Oberfläche ist mit PySide6 programmiert. Für die Abgabe muss die Technikwahl angepasst oder die Abweichung nachvollziehbar begründet werden.
2. **Konfiguration:** Die Seitenüberschriften werden aus `layout.json` geladen. Die Navigation und ein Teil des Seitenaufbaus sind jedoch direkt in `view.py` definiert. Die Konfiguration ist daher nicht vollständig datengetrieben.
3. **Aktualisierung der Ansichten:** Nach Datenänderungen werden Seiten teilweise neu aufgebaut. Das funktioniert als einfacher Ansatz, kann aber unnötige Neuerstellungen verursachen. Die Projekt-README nennt dies ebenfalls als bekannte Einschränkung.
4. **Testnachweis:** Im Projekt sind Model- und Controller-Tests dokumentiert. Ein eigener automatisierter View-Test ist im betrachteten View-Ordner nicht erkennbar. GUI-Abläufe und Fehleranzeigen sollten deshalb zusätzlich systematisch manuell geprüft oder mit geeigneten GUI-Tests abgesichert werden.
5. **Entwurfsmuster:** Observer und Strategy sind in der Planung beschrieben. Die View nutzt die Ergebnisse bzw. stellt sie dar; die Musterlogik gehört überwiegend in Model und Controller. Die Retrospektive bewertet daher nicht die vollständige Umsetzung dieser Muster durch die View.

## 3. Zusammenarbeit mit Model und Controller

Die View ist auf die Zusammenarbeit mit beiden anderen Bereichen angewiesen:

- **Zusammenarbeit mit Luca (Model):** Das Model stellt Produkt-, Bestands-, Lieferanten- und Verkaufsdaten bereit. Die View zeigt diese Daten an und nimmt Eingaben entgegen. Fachliche Regeln wie Bestandsprüfung, Preisberechnung und Datenbankzugriff bleiben im Model.
- **Zusammenarbeit mit Frederic (Controller):** Der Controller nimmt die Aktionen aus der Oberfläche entgegen, ruft die passenden Model-Funktionen auf und übergibt Ergebnisse an die View. Dazu gehören beispielsweise Suche, Produktverwaltung, Lagerbewegungen und Warenkorb.
- **Gemeinsame Integration:** Besonders wichtig sind übereinstimmende Methodennamen, Parameter und Rückgabewerte. Wenn sich eine Schnittstelle ändert, müssen View und Controller gemeinsam angepasst und anschließend mit dem Model geprüft werden.

**Erkenntnis:** Eine Oberfläche kann einzeln funktionieren und trotzdem bei der Integration scheitern, wenn die aufgerufenen Controller-Methoden oder die erwarteten Datenstrukturen nicht übereinstimmen. Frühe Abstimmung der Schnittstellen spart daher spätere Fehlerbehebung.

## 4. Konkrete Verbesserungen für das nächste Projekt

1. Schnittstellen zwischen View, Controller und Model bereits zu Projektbeginn schriftlich festlegen und gemeinsam freigeben.
2. Für jede User Story früh einen kleinen durchgängigen Ablauf integrieren und testen, statt viele Oberflächen erst am Ende zusammenzuführen.
3. Die Technologiewahl sofort an die tatsächlich verwendete Bibliothek anpassen und Änderungen dokumentieren.
4. GUI-Tests oder zumindest eine feste manuelle Testcheckliste für Normalfall, Grenzfall und Fehlerfall erstellen.
5. Wiederverwendbare Dialoge, Tabellen und Formularbausteine stärker vereinheitlichen.
6. Aktualisierungen möglichst gezielt durchführen, statt bei jeder Änderung die gesamte aktuelle Seite neu aufzubauen.
7. Änderungen zeitnah und thematisch zusammenhängend committen. Im CHANGELOG jeweils Zweck, betroffene Komponente, Arbeitspaket und Commit/PR ergänzen.
8. Vor jedem gemeinsamen Integrationsstand die Anwendung als Ganzes starten und die wichtigsten Abläufe mit Model und Controller durchspielen.

## 5. Persönlicher Lernbeitrag – Max Pechlaner (View)

Durch die Entwicklung der View habe ich gelernt, eine grafische Benutzeroberfläche übersichtlich aufzubauen und mehrere Ansichten in einer Anwendung zu verbinden. Besonders wichtig war für mich das MVC-Prinzip: Die View soll Benutzereingaben entgegennehmen und Daten anzeigen, aber keine fachlichen Lagerregeln selbst berechnen. Außerdem habe ich gelernt, wie wichtig klare Schnittstellen zum Controller und Model sind. Für zukünftige Projekte würde ich die Schnittstellen früher abstimmen, GUI-Tests früher einplanen und Änderungen regelmäßiger dokumentieren.

## 6. Offene Nachweise vor der Abgabe

- [ ] Alle View-User-Stories anhand der Akzeptanzkriterien praktisch prüfen.
- [ ] Fehlerfälle testen: leere Pflichtfelder, ungültige Mengen, keine Suchtreffer und fehlgeschlagene Datenladung.
- [ ] Gemeinsame Tests mit Model und Controller dokumentieren.
- [ ] Technikwahl in der Projektdokumentation auf PySide6 abstimmen.
- [ ] Tatsächliche Commit-IDs und Entwicklungsdaten in `view/CHANGELOG.md` ergänzen.
- [ ] Bestätigen, dass die beschriebenen Funktionen im finalen gemeinsamen Stand weiterhin funktionieren.
