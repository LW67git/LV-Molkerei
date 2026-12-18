from decimal import Decimal, InvalidOperation

from .fehler import ModelError, INVALID_QUANTITY, INVALID_PRICE

FAKTOR = {"Stk": 1, "kg": 1000, "l": 1000}
EINHEITEN = tuple(FAKTOR)


def _als_decimal(wert):
    """Zahl oder Text in Decimal umwandeln, None bei Fehler."""
    if isinstance(wert, bool):
        return None
    try:
        return Decimal(str(wert).strip().replace(",", "."))
    except (InvalidOperation, ValueError):
        return None


def menge_zu_basis(wert, einheit, null_erlaubt=False):
    """Rechnet eine Menge in die Basiseinheit um."""
    zahl = _als_decimal(wert)
    if zahl is None or not zahl.is_finite():
        raise ModelError(INVALID_QUANTITY, "Die Menge muss eine Zahl sein.", "menge")
    if zahl < 0:
        raise ModelError(INVALID_QUANTITY, "Die Menge darf nicht negativ sein.", "menge")
    if zahl == 0 and not null_erlaubt:
        raise ModelError(INVALID_QUANTITY, "Die Menge muss größer als 0 sein.", "menge")

    basis = zahl * FAKTOR[einheit]
    if basis != basis.to_integral_value():
        if einheit == "Stk":
            text = "Stückzahlen müssen ganze Zahlen sein."
        else:
            text = f"Bei {einheit} sind höchstens 3 Nachkommastellen erlaubt."
        raise ModelError(INVALID_QUANTITY, text, "menge")
    return int(basis)


def basis_zu_text(basis, einheit):
    """Menge in Basiseinheit als Anzeigetext."""
    return f"{basis_zu_zahl(basis, einheit)} {einheit}"


def preis_zu_cent(wert):
    """Prüft einen Preis in Cent."""
    zahl = _als_decimal(wert)
    if zahl is None or not zahl.is_finite() or zahl != zahl.to_integral_value():
        raise ModelError(INVALID_PRICE, "Der Preis muss eine ganze Zahl in Cent sein.", "preis_cent")
    if zahl <= 0:
        raise ModelError(INVALID_PRICE, "Der Preis muss größer als 0 sein.", "preis_cent")
    return int(zahl)


def euro_zu_cent(wert):
    """Rechnet einen Eurobetrag wie "1,49" in Cent um."""
    zahl = _als_decimal(wert)
    if zahl is None or not zahl.is_finite():
        raise ModelError(INVALID_PRICE, "Der Preis muss eine Zahl sein.", "preis")
    cent = zahl * 100
    if cent != cent.to_integral_value():
        raise ModelError(INVALID_PRICE, "Der Preis darf höchstens 2 Nachkommastellen haben.", "preis")
    if cent <= 0:
        raise ModelError(INVALID_PRICE, "Der Preis muss größer als 0 sein.", "preis")
    return int(cent)


def basis_zu_zahl(basis, einheit):
    """Menge in Basiseinheit als Zahl-Text ohne Einheit, z. B. "1,5"."""
    zahl = (Decimal(basis) / FAKTOR[einheit]).normalize()
    return format(zahl, "f").replace(".", ",")


def cent_zu_zahl(cent):
    """Cent als Zahl-Text ohne Währung, z. B. "1,49"."""
    return f"{cent / 100:.2f}".replace(".", ",")


def cent_zu_text(cent):
    """Cent als Eurobetrag."""
    return f"{cent_zu_zahl(cent)} €"


def betrag_in_cent(basismenge, preis_cent, einheit):
    """Preis für eine Menge in Cent."""
    betrag = Decimal(basismenge) * preis_cent / FAKTOR[einheit]
    return int(betrag.quantize(Decimal("1"), rounding="ROUND_HALF_UP"))
