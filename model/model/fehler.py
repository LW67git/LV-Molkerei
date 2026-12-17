MISSING_FIELD = "MISSING_FIELD"
DUPLICATE_ID = "DUPLICATE_ID"
INVALID_PRICE = "INVALID_PRICE"
INVALID_DATA = "INVALID_DATA"
INVALID_QUANTITY = "INVALID_QUANTITY"
INVALID_FILTER = "INVALID_FILTER"
PRODUCT_NOT_FOUND = "PRODUCT_NOT_FOUND"
PRODUCT_HAS_STOCK = "PRODUCT_HAS_STOCK"
PRODUCT_INACTIVE = "PRODUCT_INACTIVE"
INSUFFICIENT_STOCK = "INSUFFICIENT_STOCK"
EMPTY_CART = "EMPTY_CART"
DB_ERROR = "DB_ERROR"
SUPPLIER_NOT_FOUND = "SUPPLIER_NOT_FOUND"
INVALID_LOGIN = "INVALID_LOGIN"
USER_EXISTS = "USER_EXISTS"


class ModelError(Exception):
    """Fachlicher Fehler mit Code und Meldung."""

    def __init__(self, code, meldung, feld=None):
        super().__init__(meldung)
        self.code = code
        self.meldung = meldung
        self.feld = feld

    def __str__(self):
        return f"[{self.code}] {self.meldung}"
