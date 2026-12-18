
"""Ansicht für die Benutzeranmeldung (Login)."""

from pathlib import Path
from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout

class LoginWindow(QDialog):
    """Erstellt das Login- und Erstkonto-Fenster."""

    login_successful = Signal(str)

    def __init__(self, controller):
        # Grundaufbau des Fensters und vertikales Layout.
        super().__init__()
        self.controller = controller
        self.setup_mode = not controller.benutzer_vorhanden()
        self.setWindowTitle(
            "Molkerei – Erstkonto einrichten"
            if self.setup_mode
            else "Molkerei – Anmeldung"
        )
        self.setFixedSize(400, 520 if self.setup_mode else 460)
        self.setObjectName("loginWindow")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(12)

        # Logo und Überschriften im oberen Bereich.
        logo = QLabel("🐄")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setObjectName("loginLogo")
        layout.addWidget(logo)
        title = QLabel("MOLKEREI")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("loginTitle")
        layout.addWidget(title)
        subtitle = QLabel("Lagerverwaltung")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setObjectName("muted")
        layout.addWidget(subtitle)
        heading = QLabel(
            "Administratorkonto einrichten" if self.setup_mode else "Anmelden"
        )
        heading.setObjectName("sectionTitle")
        layout.addSpacing(15)
        layout.addWidget(heading)

        # Eingabefeld für den Benutzernamen.
        layout.addWidget(QLabel("Benutzername"))
        self.username = QLineEdit()
        self.username.setPlaceholderText("Benutzername eingeben")
        layout.addWidget(self.username)

        # Passwortfeld mit Schaltfläche zum Ein- und Ausblenden.
        layout.addWidget(QLabel("Passwort"))
        row = QHBoxLayout()
        self.password = QLineEdit()
        self.password.setPlaceholderText("Passwort eingeben")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.returnPressed.connect(self.try_login)
        row.addWidget(self.password)
        self.toggle = QPushButton("Anzeigen")
        self.toggle.setObjectName("secondaryButton")
        self.toggle.setCheckable(True)
        self.toggle.toggled.connect(self.toggle_password)
        row.addWidget(self.toggle)
        layout.addLayout(row)
        self.password_confirmation = None
        if self.setup_mode:
            layout.addWidget(QLabel("Passwort wiederholen"))
            self.password_confirmation = QLineEdit()
            self.password_confirmation.setEchoMode(QLineEdit.EchoMode.Password)
            self.password_confirmation.setPlaceholderText("Passwort erneut eingeben")
            self.password_confirmation.returnPressed.connect(self.try_login)
            layout.addWidget(self.password_confirmation)

        # Hier werden Hinweise bei fehlenden oder falschen Eingaben angezeigt.
        self.error = QLabel("")
        self.error.setObjectName("errorLabel")
        layout.addWidget(self.error)
        button = QPushButton(
            "Konto einrichten" if self.setup_mode else "Anmelden"
        )
        button.setObjectName("primaryButton")
        button.clicked.connect(self.try_login)
        layout.addWidget(button)
        layout.addStretch()
        footer = QLabel("Molkerei Lagerverwaltung")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setObjectName("muted")
        layout.addWidget(footer)
        self.setStyleSheet((Path(__file__).parent / "style.css").read_text(encoding="utf-8"))

    def toggle_password(self, visible):
        # Ändert, ob das Passwort lesbar oder verdeckt angezeigt wird.
        self.password.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)
        self.toggle.setText("Verbergen" if visible else "Anzeigen")

    def try_login(self):
        username = self.username.text().strip()
        password = self.password.text()
        if not username or not password:
            self.fehler_anzeigen("Bitte beide Felder ausfüllen.")
            return
        if self.password_confirmation is not None:
            if password != self.password_confirmation.text():
                self.fehler_anzeigen("Die Passwörter stimmen nicht überein.")
                return
            user = self.controller.erstes_benutzerkonto_anlegen(username, password)
        else:
            user = self.controller.authentifizieren(username, password)
        if user:
            self.login_successful.emit(user)
        elif not self.setup_mode:
            self.password.clear()

    def fehler_anzeigen(self, message, field=None):
        self.error.setText(message)
