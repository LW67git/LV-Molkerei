import hashlib
import hmac
import re
import secrets

from .fehler import ModelError, INVALID_DATA

BENUTZERNAME_MUSTER = re.compile(r"^[a-zA-Z0-9._-]{3,32}$")
PASSWORT_MIN_LAENGE = 4
STANDARD_BENUTZER = "admin"
STANDARD_PASSWORT = "admin"
ITERATIONEN = 600_000


def pruefe_zugangsdaten(benutzername, passwort):
    """Prüft Benutzername und Passwort für ein neues Konto."""
    if not BENUTZERNAME_MUSTER.match(benutzername):
        raise ModelError(INVALID_DATA,
                         "Der Benutzername muss 3 bis 32 Zeichen haben (Buchstaben, Ziffern, . _ -).",
                         "benutzername")
    if not PASSWORT_MIN_LAENGE <= len(passwort) <= 256:
        raise ModelError(INVALID_DATA,
                         f"Das Passwort muss mindestens {PASSWORT_MIN_LAENGE} Zeichen lang sein.",
                         "passwort")


def passwort_hashen(passwort, salt=None):
    """Gibt (salt, hash) für ein Passwort zurück."""
    salt = salt or secrets.token_bytes(16)
    hash_ = hashlib.pbkdf2_hmac("sha256", passwort.encode("utf-8"), salt, ITERATIONEN)
    return salt, hash_


def passwort_stimmt(passwort, salt, gespeicherter_hash):
    _, hash_ = passwort_hashen(passwort, salt)
    return hmac.compare_digest(hash_, gespeicherter_hash)
