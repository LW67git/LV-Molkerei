import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "model"))

from PySide6.QtWidgets import QApplication

from model import LagerModel, beispieldaten_laden
from controller import LagerController, LoginController
from view.login_view import LoginWindow
from view.view import WarehouseWindow

DB_PFAD = ROOT / "molkerei.db"


class Application:
    """Verbindet Model, View und Controller und steuert Login und Hauptfenster."""

    def __init__(self) -> None:
        self.model = LagerModel(str(DB_PFAD))
        self.model.ensure_default_admin()
        beispieldaten_laden(self.model)
        self.login_controller = LoginController(self.model)
        self.lager_controller: LagerController | None = None
        self.login: LoginWindow | None = None
        self.hauptfenster: WarehouseWindow | None = None

    def login_anzeigen(self) -> None:
        """Öffnet das Login-Fenster."""
        self.login = LoginWindow(self.login_controller)
        self.login_controller.view = self.login
        self.login.login_successful.connect(self.hauptfenster_oeffnen)
        self.login.show()

    def hauptfenster_oeffnen(self, benutzername: str) -> None:
        """Schließt das Login und öffnet die Lagerverwaltung."""
        if self.login is not None:
            self.login.close()
        self.hauptfenster = WarehouseWindow(benutzername)
        self.lager_controller = LagerController(self.model, self.hauptfenster)
        self.hauptfenster.controller_setzen(self.lager_controller)
        self.hauptfenster.logout_requested.connect(self.abmelden)
        self.hauptfenster.show()

    def abmelden(self) -> None:
        """Beendet die Sitzung und zeigt wieder das Login."""
        if self.lager_controller is not None:
            self.lager_controller.beenden()
            self.lager_controller = None
        if self.hauptfenster is not None:
            self.hauptfenster.close()
            self.hauptfenster = None
        self.login_anzeigen()

    def schliessen(self) -> None:
        """Schließt die Datenbankverbindung."""
        self.model.close()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Molkerei Lagerverwaltung")
    anwendung = Application()
    app.aboutToQuit.connect(anwendung.schliessen)
    anwendung.login_anzeigen()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
