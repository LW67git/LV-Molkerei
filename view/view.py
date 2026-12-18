
"""Hauptansicht der Molkerei-Lagerverwaltung mit den einzelnen GUI-Seiten."""

import json
from pathlib import Path
from typing import TYPE_CHECKING
from PySide6.QtCore import QRegularExpression, Signal
from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QDialog, QDialogButtonBox, QHBoxLayout, QVBoxLayout, QFormLayout, QLabel,
    QPushButton, QFrame, QStackedWidget, QAbstractItemView, QTableWidget, QTableWidgetItem,
    QLineEdit, QComboBox, QMessageBox, QHeaderView
)

if TYPE_CHECKING:
    from controller import LagerController


class WarehouseWindow(QMainWindow):
    """Erstellt Navigation, Übersichten, Formulare und Tabellen der Anwendung."""

    logout_requested = Signal()
    controller: "LagerController"  # wird über controller_setzen() gesetzt

    def __init__(self, username):
        # Konfiguration laden sowie das Hauptfenster vorbereiten.
        super().__init__()
        self.username = username
        self.products = []
        self.kennzahlen = {"artikel": 0, "kategorien": 0, "ausreichend": 0,
                           "unter_mindestbestand": 0, "nicht_verfuegbar": 0}
        self.kritisch = []
        self.nicht_verfuegbar = []
        self.suppliers = []
        self.warenkorb = None
        self.product_table_widget = None
        self.cart_table = None
        self.cart_total_label = None
        self.auswahl = None
        self.folder = Path(__file__).parent
        self.config = json.loads((self.folder / "layout.json").read_text(encoding="utf-8"))

        self.page = 0
        self.menu_open = False
        self.setWindowTitle("Molkerei – Lagerverwaltung")
        self.resize(1200, 760)
        self.build()
        self.setStyleSheet((self.folder / "style.css").read_text(encoding="utf-8"))

    def controller_setzen(self, controller):
        # Controller merken und alle Daten einmal laden.
        self.controller = controller
        controller.produkte_laden()
        controller.lieferanten_laden()
        controller.warenkorb_anzeigen()
        self.show_page(0)

    # Methoden, die der Controller aufruft
    def produkte_anzeigen(self, produkte, kennzahlen, kritisch, nicht_verfuegbar):
        self.products = produkte
        self.kennzahlen = kennzahlen
        self.kritisch = kritisch
        self.nicht_verfuegbar = nicht_verfuegbar
        if self.stack.count():
            self.show_page(self.page)

    def suchergebnis_anzeigen(self, produkte):
        if self.product_table_widget is not None:
            self._fill_product_table(self.product_table_widget, produkte)

    def lieferanten_anzeigen(self, suppliers):
        self.suppliers = suppliers
        if self.page == 6 and self.stack.count():
            self.show_page(self.page)

    def warenkorb_anzeigen(self, warenkorb):
        self.warenkorb = warenkorb
        self._fill_cart_table()

    def fehler_anzeigen(self, message, field=None):
        QMessageBox.warning(self, "Fehler", message)

    def nachricht_anzeigen(self, message):
        QMessageBox.information(self, "Erfolg", message)

    def build(self):
        # Grundlayout mit linker Navigation und rechtem Inhaltsbereich aufbauen.
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0,0,0,0)
        root.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(225)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(12,22,12,16)
        brand = QLabel("MOLKEREI")
        brand.setObjectName("brand")
        side.addWidget(brand)
        sub = QLabel("Lagerverwaltung")
        sub.setObjectName("sidebarSubtitle")
        side.addWidget(sub)
        side.addSpacing(20)
        self.nav = {}
        self.add_nav(side, 0, "▦   Produktübersicht")
        self.toggle = QPushButton("▰   Artikel ändern     ›")
        self.toggle.setObjectName("navButton")
        self.toggle.clicked.connect(self.toggle_menu)
        side.addWidget(self.toggle)
        self.submenu = QWidget()
        sublayout = QVBoxLayout(self.submenu)
        sublayout.setContentsMargins(18,0,0,5)
        for i, text in [(1,"＋   Artikel hinzufügen"),(2,"✎   Artikel bearbeiten"),(3,"×   Artikel entfernen")]:
            self.add_nav(sublayout, i, text, "subNavButton")
        self.submenu.hide()
        side.addWidget(self.submenu)
        self.add_nav(side,4,"↓   Wareneingang")
        self.add_nav(side,5,"↑   Warenausgang")
        self.add_nav(side,6,"▤   Lieferanten")
        self.add_nav(side,7,"⚠   Unter Mindestbestand")
        self.add_nav(side,9,"⛔   Nicht verfügbar")
        self.add_nav(side,8,"▣   Verkauf")
        side.addStretch()
        user = QLabel(f"Angemeldet: {self.username}\nAdministrator")
        user.setObjectName("userLabel")
        side.addWidget(user)
        logout = QPushButton("↪   Abmelden")
        logout.setObjectName("logoutButton")
        logout.clicked.connect(self.logout_requested.emit)
        side.addWidget(logout)

        content = QWidget()
        col = QVBoxLayout(content)
        col.setContentsMargins(0,0,0,0)
        col.setSpacing(0)
        top = QFrame()
        top.setObjectName("topbar")
        top_layout = QVBoxLayout(top)
        top_layout.setContentsMargins(25,18,25,16)
        self.title = QLabel()
        self.title.setObjectName("pageTitle")
        self.subtitle = QLabel("Molkerei Lagerverwaltung")
        self.subtitle.setObjectName("muted")
        top_layout.addWidget(self.title)
        top_layout.addWidget(self.subtitle)
        col.addWidget(top)
        self.stack = QStackedWidget()
        col.addWidget(self.stack,1)
        root.addWidget(sidebar)
        root.addWidget(content,1)

    def add_nav(self, layout, page, text, obj="navButton"):
        # Einen Navigationsbutton erzeugen und mit der passenden Seite verbinden.
        b = QPushButton(text)
        b.setObjectName(obj)
        b.setCheckable(True)
        b.clicked.connect(lambda checked=False, p=page: self.show_page(p))
        layout.addWidget(b)
        self.nav[page] = b

    def toggle_menu(self):
        # Untermenü für Artikel hinzufügen, bearbeiten und entfernen öffnen/schließen.
        self.menu_open = not self.menu_open
        self.submenu.setVisible(self.menu_open)
        self.toggle.setText("▰   Artikel ändern     ⌄" if self.menu_open else "▰   Artikel ändern     ›")

    def show_page(self, page):
        # Gewählte Seite anzeigen und die Markierung der Navigation aktualisieren.
        self.page = page
        self.product_table_widget = None
        self.cart_table = None
        self.cart_total_label = None
        if page in (1,2,3) and not self.menu_open:
            self.menu_open = True
            self.submenu.show()
            self.toggle.setText("▰   Artikel ändern     ⌄")
        for key, btn in self.nav.items():
            btn.setChecked(key == page)
        self.title.setText(self.config["pages"][page]["title"])
        widget = self.make_page(page)
        self.stack.addWidget(widget)
        self.stack.setCurrentWidget(widget)
        # Remove the old page to keep only the active page in memory.
        while self.stack.count() > 1:
            old = self.stack.widget(0)
            if old is None:
                break
            self.stack.removeWidget(old)
            old.deleteLater()


    def make_page(self, page):
        # Je nach Seitennummer die passende Oberfläche erstellen.
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(25,22,25,22)
        layout.setSpacing(14)
        if page == 0:
            self.overview_page(layout)
        elif page in (1,2,3):
            self.article_form(layout,page)
        elif page in (4,5):
            self.movement_form(layout,page)
        elif page == 6:
            self.supplier_page(layout)
        elif page == 7:
            layout.addLayout(self.stats())
            warning = QLabel("Artikel unter dem Mindestbestand")
            warning.setObjectName("cautionLabel")
            layout.addWidget(warning)
            layout.addWidget(self.minimum_table(),1)
        elif page == 8:
            self.sale_page(layout)
        elif page == 9:
            layout.addLayout(self.stats())
            warning = QLabel("Diese Artikel haben keinen Bestand mehr")
            warning.setObjectName("warningLabel")
            layout.addWidget(warning)
            layout.addWidget(self.unavailable_table(),1)
        layout.addStretch()
        return w

    def overview_page(self, layout):
        # Kennzahlen, Suche mit Kategorie-Filter und Produkttabelle.
        layout.addLayout(self.stats())
        search_row = QHBoxLayout()
        search = QLineEdit()
        search.setPlaceholderText("Artikel suchen (Nummer, Bezeichnung oder EAN) …")
        group = QComboBox()
        group.addItem("Alle Kategorien", "")
        for kategorie in self.controller.kategorien_laden():
            group.addItem(kategorie, kategorie)
        search_row.addWidget(search, 1)
        search_row.addWidget(group)
        layout.addLayout(search_row)
        table = self.product_table()
        self.product_table_widget = table

        def suchen():
            self.controller.produkte_suchen(search.text(), group.currentData())

        search.textChanged.connect(suchen)
        group.currentIndexChanged.connect(suchen)
        layout.addWidget(table,1)
        add = QPushButton("+ Neuer Artikel")
        add.setObjectName("primaryButton")
        add.clicked.connect(lambda: self.show_page(1))
        layout.addWidget(add)

    def stats(self):
        # Kennzahlen aus dem Model als Karten darstellen.
        row = QHBoxLayout()
        vals = [
            ("Artikel gesamt", self.kennzahlen["artikel"], ""),
            ("Produktgruppen", self.kennzahlen["kategorien"], ""),
            ("Bestand ausreichend", self.kennzahlen["ausreichend"], ""),
            ("Unter Mindestbestand", self.kennzahlen["unter_mindestbestand"], "Gelb"),
            ("Nicht verfügbar", self.kennzahlen["nicht_verfuegbar"], "Rot"),
        ]
        for label,value,farbe in vals:
            # Gelbe bzw. rote Karten heben Warnungen hervor (Styles in style.css).
            card = QFrame()
            card.setObjectName("statCard" + farbe)
            box = QVBoxLayout(card)
            l = QLabel(label); l.setObjectName("muted")
            n = QLabel(str(value)); n.setObjectName("statNumber" + farbe)
            box.addWidget(l); box.addWidget(n); row.addWidget(card)
        return row

    def product_table(self):
        # Alle Artikel in einer nicht direkt bearbeitbaren Tabelle anzeigen.
        cols = ["Artikel-ID","Bezeichnung","Kategorie","Preis","Bestand","Mindestbestand","EAN","Status"]
        t = QTableWidget(0,len(cols))
        t.setHorizontalHeaderLabels(cols)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        t.horizontalHeader().setStretchLastSection(True)
        t.verticalHeader().setVisible(False)
        self._fill_product_table(t, self.products)
        t.cellDoubleClicked.connect(lambda row, _column: self.edit_product(t, row))
        return t

    def _fill_product_table(self, table, products):
        table.setRowCount(len(products))
        for r,p in enumerate(products):
            vals = [p.artikel_nr, p.bezeichnung, p.kategorie, p.preis_text, p.bestand_text,
                    p.mindestbestand_text, p.ean or "", p.status]
            for c,val in enumerate(vals):
                table.setItem(r,c,QTableWidgetItem(val))

    def edit_product(self, table, row):
        # Doppelklick auf eine Zeile öffnet diesen Artikel im Bearbeiten-Formular.
        item = table.item(row, 0)
        self.auswahl = item.text() if item else None
        self.show_page(2)

    def minimum_table(self):
        # Ergebnis der Mindestbestand-Auswertung aus dem Model anzeigen.
        t = QTableWidget(len(self.kritisch),5)
        t.setHorizontalHeaderLabels(["Artikel-ID","Bezeichnung","Bestand","Mindestbestand","Fehlmenge"])
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        t.verticalHeader().setVisible(False)
        for r,p in enumerate(self.kritisch):
            vals = [p.artikel_nr, p.bezeichnung, p.bestand_text, p.mindestbestand_text, p.fehlmenge_text]
            for c,val in enumerate(vals): t.setItem(r,c,QTableWidgetItem(val))
        return t

    def unavailable_table(self):
        # Ergebnis der Auswertung „nicht verfügbar“ (Bestand 0) aus dem Model anzeigen.
        t = QTableWidget(len(self.nicht_verfuegbar),4)
        t.setHorizontalHeaderLabels(["Artikel-ID","Bezeichnung","Kategorie","Mindestbestand"])
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        t.verticalHeader().setVisible(False)
        for r,p in enumerate(self.nicht_verfuegbar):
            vals = [p.artikel_nr, p.bezeichnung, p.kategorie, p.mindestbestand_text]
            for c,val in enumerate(vals): t.setItem(r,c,QTableWidgetItem(val))
        return t

    def _product_selector(self):
        # Auswahlfeld mit allen Artikeln, vorausgewählt ist der zuletzt angeklickte Artikel.
        selector = QComboBox()
        for product in self.products:
            selector.addItem(f"{product.artikel_nr} – {product.bezeichnung}", product.artikel_nr)
        if self.auswahl:
            selector.setCurrentIndex(max(0, selector.findData(self.auswahl)))
        selector.currentIndexChanged.connect(
            lambda _index: setattr(self, "auswahl", selector.currentData())
        )
        return selector

    def article_form(self, layout, mode):
        labels = ["", "Neuen Artikel anlegen", "Artikel bearbeiten", "Artikel deaktivieren"]
        heading = QLabel(labels[mode])
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)

        selector = self._product_selector()
        if mode != 1:
            layout.addWidget(selector)

        form_widget = QWidget()
        form = QFormLayout(form_widget)
        fields = {
            "artikel_nr": QLineEdit(),
            "bezeichnung": QLineEdit(),
            "kategorie": QComboBox(),
            "preis": QLineEdit(),
            "einheit": QComboBox(),
            "mindestbestand": QLineEdit(),
            "ean": QLineEdit(),
        }
        fields["artikel_nr"].setPlaceholderText("Automatisch vergeben, wenn leer")
        fields["preis"].setPlaceholderText("z. B. 1,49")
        fields["mindestbestand"].setPlaceholderText("in der gewählten Einheit, z. B. 10")
        fields["kategorie"].addItems(self.controller.kategorien_laden())
        fields["einheit"].addItems(self.controller.einheiten_laden())
        for key, label in (
            ("artikel_nr", "Artikel-ID"),
            ("bezeichnung", "Bezeichnung"),
            ("kategorie", "Produktgruppe"),
            ("preis", "Verkaufspreis (€)"),
            ("einheit", "Einheit"),
            ("mindestbestand", "Mindestbestand"),
            ("ean", "EAN (optional)"),
        ):
            form.addRow(label, fields[key])
        stock_label = QLabel()
        if mode != 1:
            form.addRow("Bestand", stock_label)

        def fill(_index=0):
            product = self.products[selector.currentIndex()] if self.products else None
            if product is None:
                return
            values = {
                "artikel_nr": product.artikel_nr,
                "bezeichnung": product.bezeichnung,
                "kategorie": product.kategorie,
                "preis": product.preis_zahl,
                "einheit": product.einheit,
                "mindestbestand": product.mindestbestand_zahl,
                "ean": product.ean or "",
            }
            for key, value in values.items():
                widget = fields[key]
                if isinstance(widget, QComboBox):
                    widget.setCurrentText(value)
                else:
                    widget.setText(value)
                widget.setEnabled(mode == 2 and key != "artikel_nr")
            stock_label.setText(product.bestand_text)

        if mode != 1:
            selector.currentIndexChanged.connect(fill)
            fill()
        layout.addWidget(form_widget)

        buttons = QHBoxLayout()
        cancel = QPushButton("Abbrechen")
        cancel.setObjectName("secondaryButton")
        cancel.clicked.connect(lambda: self.show_page(0))
        action = QPushButton("Artikel deaktivieren" if mode == 3 else "Speichern")
        action.setObjectName("dangerButton" if mode == 3 else "primaryButton")
        action.setEnabled(mode == 1 or bool(self.products))
        action.clicked.connect(
            lambda: self.article_action(mode, fields, selector.currentData())
        )
        buttons.addStretch()
        buttons.addWidget(cancel)
        buttons.addWidget(action)
        layout.addLayout(buttons)

    def article_action(self, mode, fields, product_id):
        if mode == 3:
            answer = QMessageBox.question(
                self,
                "Artikel deaktivieren",
                f"Soll {product_id} deaktiviert werden?",
            )
            if answer == QMessageBox.StandardButton.Yes and self.controller.produkt_entfernen(product_id):
                self.auswahl = None
                self.show_page(0)
            return

        data = {
            key: widget.currentText() if isinstance(widget, QComboBox) else widget.text().strip()
            for key, widget in fields.items()
        }
        if mode == 1:
            ok = self.controller.produkt_anlegen(data)
        else:
            data.pop("artikel_nr")
            ok = self.controller.produkt_bearbeiten(product_id, data)
        if ok:
            self.show_page(0)

    def movement_form(self, layout, mode):
        incoming = mode == 4
        heading = QLabel("Wareneingang buchen" if incoming else "Warenausgang buchen")
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)

        form = QFormLayout()
        article = self._product_selector()
        amount = QLineEdit()
        amount.setPlaceholderText("Menge in der Produkteinheit, z. B. 1,5")
        unit = QLabel()
        form.addRow("Artikel", article)
        form.addRow("Menge", amount)
        form.addRow("Einheit / Bestand", unit)

        def show_unit(_index=0):
            if self.products:
                product = self.products[article.currentIndex()]
                unit.setText(f"{product.einheit}  (aktuell {product.bestand_text})")

        article.currentIndexChanged.connect(show_unit)
        show_unit()

        mhd = QLineEdit()
        reason = QComboBox()
        if incoming:
            mhd.setPlaceholderText("TT.MM.JJJJ")
            form.addRow("Mindesthaltbarkeitsdatum", mhd)
        else:
            reason.addItems(self.controller.abgangsgruende_laden())
            form.addRow("Abgangsgrund", reason)
        layout.addLayout(form)

        button = QPushButton("Wareneingang buchen" if incoming else "Warenausgang buchen")
        button.setObjectName("primaryButton")
        button.setEnabled(bool(self.products))

        def book():
            product_id = article.currentData()
            if incoming:
                ok = self.controller.wareneingang(product_id, amount.text().strip(), mhd.text().strip())
            else:
                ok = self.controller.warenausgang(product_id, amount.text().strip(), reason.currentText())
            if ok:
                self.show_page(0)

        button.clicked.connect(book)
        layout.addWidget(button)

    def supplier_page(self, layout):
        buttons = QHBoxLayout()
        add_button = QPushButton("Lieferant hinzufügen")
        edit_button = QPushButton("Lieferant bearbeiten")
        remove_button = QPushButton("Lieferant löschen")
        for button in (add_button, edit_button, remove_button):
            button.setObjectName("primaryButton" if button is add_button else "secondaryButton")
            buttons.addWidget(button)
        layout.addLayout(buttons)

        table = QTableWidget(len(self.suppliers), 7)
        table.setHorizontalHeaderLabels([
            "Lieferantennr.", "Name", "Ort", "Status", "Adresse", "Telefon", "E-Mail"
        ])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        for row, supplier in enumerate(self.suppliers):
            values = (
                supplier.lieferant_nr,
                supplier.name,
                supplier.ort,
                supplier.status,
                supplier.adresse,
                supplier.telefon,
                supplier.email,
            )
            for column, value in enumerate(values):
                table.setItem(row, column, QTableWidgetItem(value))
        layout.addWidget(table, 1)

        def selected_supplier():
            row = table.currentRow()
            return self.suppliers[row] if 0 <= row < len(self.suppliers) else None

        add_button.clicked.connect(self._add_supplier)
        edit_button.clicked.connect(lambda: self._edit_supplier(selected_supplier()))
        remove_button.clicked.connect(lambda: self._remove_supplier(selected_supplier()))
        table.cellDoubleClicked.connect(lambda _row, _column: self._edit_supplier(selected_supplier()))

    def _supplier_dialog(self, save, supplier=None):
        # Dialog bleibt offen, bis der Controller das Speichern bestätigt.
        dialog = QDialog(self)
        dialog.setWindowTitle("Lieferant bearbeiten" if supplier else "Lieferant hinzufügen")
        form = QFormLayout(dialog)
        fields = {}
        for key, label in (
            ("name", "Name"),
            ("ort", "Ort"),
            ("adresse", "Adresse"),
            ("telefon", "Telefon"),
            ("email", "E-Mail"),
        ):
            field = QLineEdit(getattr(supplier, key) if supplier else "")
            if key == "telefon":
                # Nur Ziffern, Leerzeichen und ein + am Anfang eintippbar
                field.setValidator(QRegularExpressionValidator(QRegularExpression(r"^\+?[0-9 ]*$"), field))
            fields[key] = field
            form.addRow(label, field)
        status = QComboBox()
        status.addItems(self.controller.lieferant_status_laden())
        status.setCurrentText(supplier.status if supplier else "Aktiv")
        fields["status"] = status
        form.addRow("Status", status)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )

        def ok():
            data = {
                key: field.currentText() if isinstance(field, QComboBox) else field.text().strip()
                for key, field in fields.items()
            }
            if save(data):
                dialog.accept()

        buttons.accepted.connect(ok)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        dialog.exec()

    def _add_supplier(self):
        self._supplier_dialog(self.controller.lieferant_anlegen)

    def _edit_supplier(self, supplier):
        if supplier is None:
            self.fehler_anzeigen("Bitte zuerst einen Lieferanten in der Tabelle auswählen.")
            return
        self._supplier_dialog(
            lambda data: self.controller.lieferant_bearbeiten(supplier.lieferant_nr, data),
            supplier,
        )

    def _remove_supplier(self, supplier):
        if supplier is None:
            self.fehler_anzeigen("Bitte zuerst einen Lieferanten in der Tabelle auswählen.")
            return
        answer = QMessageBox.question(
            self,
            "Lieferant löschen",
            f"Soll {supplier.name} wirklich gelöscht werden?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.controller.lieferant_entfernen(supplier.lieferant_nr)

    def sale_page(self, layout):
        heading = QLabel("Verkauf")
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)
        form = QFormLayout()
        product = self._product_selector()
        amount = QLineEdit("1")
        form.addRow("Artikel", product)
        form.addRow("Menge", amount)
        layout.addLayout(form)

        add_button = QPushButton("Zum Warenkorb hinzufügen")
        add_button.setObjectName("primaryButton")
        add_button.setEnabled(bool(self.products))
        add_button.clicked.connect(
            lambda: self.controller.warenkorb_hinzufuegen(product.currentData(), amount.text().strip())
        )
        layout.addWidget(add_button)

        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(
            ["Artikel-ID", "Bezeichnung", "Menge", "Einzelpreis", "Summe"]
        )
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout.addWidget(self.cart_table, 1)

        self.cart_total_label = QLabel()
        self.cart_total_label.setObjectName("sectionTitle")
        layout.addWidget(self.cart_total_label)
        self._fill_cart_table()

        actions = QHBoxLayout()
        change_button = QPushButton("Menge der Auswahl ändern")
        remove_button = QPushButton("Auswahl entfernen")
        clear_button = QPushButton("Warenkorb leeren")
        checkout_button = QPushButton("Verkauf abschließen")
        checkout_button.setObjectName("primaryButton")
        for button in (change_button, remove_button, clear_button):
            button.setObjectName("secondaryButton")
            actions.addWidget(button)
        actions.addStretch()
        actions.addWidget(checkout_button)
        layout.addLayout(actions)
        change_button.clicked.connect(lambda: self._change_cart_item(amount.text().strip()))
        remove_button.clicked.connect(self._remove_cart_item)
        clear_button.clicked.connect(self.controller.warenkorb_leeren)
        checkout_button.clicked.connect(self.controller.verkauf_abschliessen)

    def _fill_cart_table(self):
        if self.cart_table is None or self.cart_total_label is None or self.warenkorb is None:
            return
        positionen = self.warenkorb.positionen
        self.cart_table.setRowCount(len(positionen))
        for row, position in enumerate(positionen):
            values = [
                position.produkt.artikel_nr,
                position.produkt.bezeichnung,
                position.menge_text,
                position.produkt.preis_text,
                position.summe_text,
            ]
            for column, value in enumerate(values):
                self.cart_table.setItem(row, column, QTableWidgetItem(value))
        self.cart_total_label.setText(f"Gesamtsumme: {self.warenkorb.summe_text}")

    def _selected_cart_item(self):
        row = self.cart_table.currentRow() if self.cart_table is not None else -1
        item = self.cart_table.item(row, 0) if self.cart_table is not None and row >= 0 else None
        if item is None:
            self.fehler_anzeigen("Bitte zuerst eine Position im Warenkorb auswählen.")
            return None
        return item.text()

    def _change_cart_item(self, amount):
        product_id = self._selected_cart_item()
        if product_id:
            self.controller.warenkorb_aendern(product_id, amount)

    def _remove_cart_item(self):
        product_id = self._selected_cart_item()
        if product_id:
            self.controller.warenkorb_entfernen(product_id)
