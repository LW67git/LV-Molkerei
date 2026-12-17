import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "LV_Molkerei-Model"
if str(MODEL_PATH) not in sys.path:
    sys.path.insert(0, str(MODEL_PATH))

from model import LagerModel
from controller import LagerController, LoginController
from Molkerei_GUI.view.login_view import LoginWindow
from Molkerei_GUI.view.view import WarehouseWindow


class Application:
    """Startet mit dem Login und wechselt danach ins Hauptfenster."""

    def __init__(self) -> None:
        self.model = LagerModel(str(ROOT / "molkerei.db"))
        self.model.ensure_default_admin()
        self.login_controller = LoginController(self.model)
        self.lager_controller: LagerController | None = None
        self.main: WarehouseWindow | None = None
        self.login: LoginWindow | None = None
        self.show_login()

    def show_login(self) -> None:
        self.login = LoginWindow(self.login_controller)
        self.login_controller.view = self.login
        self.login.login_successful.connect(self.open_main)
        self.login.show()

    def open_main(self, username: str) -> None:
        if self.login is not None:
            self.login.close()
        self.main = WarehouseWindow(username)
        self.lager_controller = LagerController(self.model, self.main)
        self.main.controller_setzen(self.lager_controller)
        self.main.logout_requested.connect(self.back_to_login)
        self.main.show()

    def back_to_login(self) -> None:
        if self.lager_controller is not None:
            self.lager_controller.beenden()
        if self.main is not None:
            self.main.close()
        self.show_login()

    def close(self) -> None:
        self.model.close()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Molkerei Lagerverwaltung")
    application = Application()
    app.aboutToQuit.connect(application.close)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

