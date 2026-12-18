import os

from model import LagerModel, beispieldaten_laden

# molkerei.db wird im selben Ordner wie diese Datei angelegt
PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "molkerei.db")


def datenbank_befuellen():
    model = LagerModel(PFAD)
    beispieldaten_laden(model)  # nur, wenn die Datenbank noch leer ist
    print(f"Datenbank: {PFAD}")
    for p in model.load_products():
        print(f"  {p.artikel_nr}  {p.bezeichnung:30} {p.bestand_text:>10}")
    print()
    model.close()


if __name__ == "__main__":
    datenbank_befuellen()
