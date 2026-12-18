# Retrospektive Model

## Soll-Ist-Vergleich

Geplant waren drei Arbeitspakete: #273 Klassenstruktur, #275 Datenbank und #283 Kernaufgaben. Alle drei waren
am 15.12. fertig. Das Model kann Produkte verwalten, suchen, Zu- und Abgänge buchen und speichert alles in
SQLite. Die Auswertung „Unter Mindestbestand“ funktioniert. Zusätzlich gibt es Chargen mit MHD, den Verkauf
und mehr Auswertungen als geplant. Den Lagerplatz habe ich nicht umgesetzt. Am Ende laufen 86 Tests ohne Fehler.

Fertig war das Model eigentlich zu spät, weil die Arbeitspakete fast alle kurz vor dem Zusammenführen erledigt wurden.

## Was anders gelaufen ist

Beim Zusammenführen am 17.12. hat sich gezeigt, dass View und Controller Lieferanten und Login brauchen. Dafür gab
es im Model noch nichts, also habe ich Lieferant und Benutzer erst da dazugeschrieben. Auch der Preis hat nicht
gepasst: Der Controller hat Euro geschickt, mein Model wollte Cent.

Außerdem wurde gleichzeitig an einer zweiten Version vom Model gearbeitet. Wir haben dann meinen Stand von
AP #283 genommen und nur das ergänzt, was noch gefehlt hat.

Am 18.12. ist das Programm mit einem ImportError nicht gestartet. Grund war eine fast leere `model/__init__.py`
im Hauptordner, die das eigentliche Model-Paket verdeckt hat. Nach dem Löschen hat es funktioniert.

## Schwierigkeiten mit der SQL-Datenbank

Am schwierigsten war für mich das Datenbanksystem. Ich musste mir überlegen, wie die Tabellen zusammenhängen
(Produkt, Charge, Buchung, Verkauf). Der Bestand wird nicht direkt gespeichert, sondern aus den Chargen
berechnet, und beim Abgang wird zuerst die Charge mit dem frühesten MHD genommen. Das richtig hinzubekommen
hat gedauert. Auch die Transaktionen beim Verkauf waren schwierig, weil alles oder nichts gespeichert werden muss.

Noch nicht gelöst ist, dass die `molkerei.db` an zwei Orten angelegt wird: über `main.py` im Projektordner, über
`datenbank_anlegen.py` und `demo_model.py` im Ordner `model/`.

## Zusammenarbeit

Gut war, dass das Model View und Controller nicht kennt. So konnte ich es allein schreiben und testen. Nicht gut
war, dass wir die Methoden nicht früh genug miteinander abgesprochen haben. Was die anderen brauchen, haben wir
erst beim Zusammenführen gemerkt.

## Was ich nächstes Mal besser mache

- Gleich am Anfang mit Controller und View festlegen, welche Methoden das Model hat.
- Die Arbeitspakete besser über die Zeit verteilen und früher ins Git stellen.
- Die Datenbank zuerst auf Papier planen und nur einen Ort für die `molkerei.db` verwenden.

## Persönliches Lernen

Ich habe vor allem gelernt, Probleme Schritt für Schritt zu lösen, statt gleich alles auf einmal zu ändern. Besonders viel mitgenommen habe ich beim Umgang mit Python zusammen mit SQLite, also wie man Tabellen anlegt, Daten speichert und Fehler in der Datenbank findet. Außerdem habe ich gemerkt, wie wichtig Absprachen mit meinen Teampartnern sind, damit Model, View und Controller am Ende zusammenpassen. Das nächste Mal würde ich mich früher und öfter mit dem Team abstimmen.


