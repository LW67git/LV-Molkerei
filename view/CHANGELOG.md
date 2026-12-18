# CHANGELOG – View (Max Pechlaner)

Dieses Änderungsprotokoll dokumentiert ausschließlich den View-Bereich der
Lagerverwaltung Molkerei. Es ist kein Ersatz für die Git-Commit-Historie.
Konkrete Commit-Hashes, Pull Requests und tatsächliche Entwicklungstage müssen
nachträglich anhand des Git-Repositories ergänzt werden.

## Projektstand 18.12.2026 – Dokumentationsabgleich

> Das Datum bezeichnet den Abgleich mit dem bereitgestellten Projektstand,
> nicht automatisch den tatsächlichen Umsetzungstag jeder Funktion.

| Datum | Beitragende Person | Änderung und Zweck | Betroffene Komponente | Arbeitspaket / Bezug | Commit / PR |
|---|---|---|---|---|---|
| Entwicklungstermin nachtragen | Max Pechlaner | Hauptfenster mit linker Navigation, Kopfbereich und wechselbarem Inhaltsbereich umgesetzt. Dient als einheitlicher Einstieg in die Lagerverwaltung. | `view/view.py` – `WarehouseWindow`, `build()`, `show_page()` | View: Hauptfenster und Navigation; User Story „Navigation und Produktübersicht“ | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Produktübersicht mit Kennzahlen, Suche, Kategorieauswahl und Produkttabelle umgesetzt. Damit können Lagerdaten übersichtlich angezeigt und gefiltert werden. | `view/view.py` – `overview_page()`, `stats()`, `product_table()` | View: Produktübersicht und Suche | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Untermenü „Artikel ändern“ mit den Ansichten Hinzufügen, Bearbeiten und Entfernen ergänzt. Dient zur gebündelten Navigation der Artikelverwaltung. | `view/view.py` – `toggle_menu()`, `article_form()` | View: Artikelverwaltung; User Stories Artikel hinzufügen/bearbeiten/entfernen | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Formulare für Artikel sowie Dialoge für Wareneingang und Warenausgang erstellt. Eingaben werden über Controller-Aufrufe weitergegeben; die View übernimmt keine Lager-Fachlogik. | `view/view.py` – `article_form()`, `article_action()`, `movement_form()` | View: Artikel- und Lagerbewegungsformulare | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Lieferantenansicht mit Auswahl sowie Dialogen zum Hinzufügen, Bearbeiten und Entfernen umgesetzt. | `view/view.py` – `supplier_page()`, `_supplier_dialog()` und zugehörige Aktionen | View: Lieferantenverwaltung | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Ansichten für Mindestbestand und nicht verfügbare Produkte ergänzt. Kritische Bestände werden in eigenen Übersichten dargestellt. | `view/view.py` – `minimum_table()`, `unavailable_table()` | View: Bestandswarnungen und Auswertungsanzeige | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Warenkorb- und Verkaufsansicht mit Positionen, Mengenänderung und Entfernen von Positionen umgesetzt. | `view/view.py` – `sale_page()`, `_fill_cart_table()`, `_change_cart_item()`, `_remove_cart_item()` | View: Verkaufsoberfläche / Warenkorb | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Anmelde- und Erstkonto-Fenster ergänzt. Enthält Benutzername, Passwort, Passwortbestätigung beim Einrichten sowie Ein-/Ausblenden des Passworts. | `view/login_view.py` – `LoginWindow` | View: Login und Einstieg in die Anwendung | Nachtragen |
| Entwicklungstermin nachtragen | Max Pechlaner | Zentrales Styling und ausgelagerte Seitenkonfiguration verwendet. Farben, Navigation, Tabellen, Eingabefelder und Meldungen erhalten ein einheitliches Erscheinungsbild. | `view/style.css`, `view/layout.json`, `view/view.py` | View: einheitliches UI-Design und Konfiguration | Nachtragen |
| 18.12.2026 | Max Pechlaner | CHANGELOG mit den vorhandenen View-Komponenten und den Anforderungen abgeglichen. Nicht belegte Entwicklungsdaten und Commit-IDs bewusst als nachzutragen markiert. | `view/CHANGELOG.md` | Dokumentation / Nachvollziehbarkeit | Dokumentationscommit ergänzen |

## Abgleich mit Planung und Entwurf

- **MVC:** Die View stellt Daten dar, nimmt Benutzereingaben entgegen und ruft Controller-Methoden auf. Fachliche Lagerregeln und Datenbankzugriffe gehören nicht in die View.
- **Schnittstelle:** Im Code werden unter anderem Controller-Aufrufe wie `produkte_laden()`, `produkte_suchen()`, `lieferanten_laden()` und `warenkorb_anzeigen()` verwendet. Die konkreten Methodennamen müssen mit der aktuellen Controller-Schnittstellendokumentation übereinstimmen.
- **Observer:** In der Planung ist vorgesehen, dass das Model bei Bestandsänderungen Beobachter informiert. Die View zeigt die vom Controller gelieferten aktualisierten Daten an. Die Observer-Implementierung selbst ist nicht Aufgabe der View und darf nicht allein aufgrund der Anzeige als vollständig umgesetzt dokumentiert werden.
- **Strategy:** Die Planung sieht getrennte Auswertungsstrategien vor. Die View stellt Auswertungsergebnisse dar; Auswahl und Ausführung der Strategien liegen bei Controller/Model.
- **Technologieabweichung:** In der bereitgestellten Technikwahl steht Tkinter. Der tatsächliche View-Code importiert und verwendet jedoch PySide6. Das ist eine wesentliche Abweichung und sollte in der Projektdokumentation einheitlich korrigiert bzw. begründet werden.
- **Abnahmekriterien:** Die vorhandenen View-Funktionen decken viele geplante Bereiche ab. Ob jedes einzelne Akzeptanzkriterium – insbesondere alle Fehler-, Grenz- und Responsivitätsfälle – erfüllt ist, muss durch konkrete Tests nachgewiesen werden.


