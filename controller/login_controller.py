from __future__ import annotations

from model import LagerModel, ModelError

from .ansicht import Ansicht


class LoginController:
    """Connects the login view with the user model.

    Args:
        model (LagerModel): The model for login and user data.
        view (Ansicht | None): The login view.
    """

    def __init__(self, model: LagerModel, view: Ansicht | None = None) -> None:
        self._model = model
        self.view = view

    def benutzer_vorhanden(self) -> bool:
        """Checks whether a user account exists."""
        return self._model.has_users()

    def erstes_benutzerkonto_anlegen(self, benutzername: str, passwort: str) -> str | None:
        """Creates the first administrator account.

        Args:
            benutzername (str): The new administrator name.
            passwort (str): The new administrator password.
        """
        try:
            return self._model.create_initial_admin(benutzername, passwort)
        except ModelError as fehler:
            self._fehler(fehler)
            return None

    def authentifizieren(self, benutzername: str, passwort: str) -> str | None:
        """Checks the login data.

        Args:
            benutzername (str): The user name.
            passwort (str): The user password.
        """
        try:
            return self._model.authenticate_user(benutzername, passwort)
        except ModelError as fehler:
            self._fehler(fehler)
            return None

    def _fehler(self, fehler: ModelError) -> None:
        """Shows a model error in the view.

        Args:
            fehler (ModelError): The error from the model.
        """
        if self.view is not None:
            self.view.fehler_anzeigen(fehler.meldung, fehler.feld)
