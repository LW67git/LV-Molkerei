import os

from model import (Beobachter, LagerModel, MindestbestandStrategie, ModelError,
                   WarenwertStrategie, beispieldaten_laden, cent_zu_text)


class KonsolenBeobachter(Beobachter):
    """Gibt Änderungen im Model auf der Konsole aus."""

    def aktualisieren(self, ereignis, daten):
        print(f"  -> Beobachter: {ereignis}")


PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "molkerei.db")
model = LagerModel(PFAD)
beispieldaten_laden(model)
model.anmelden(KonsolenBeobachter())

print("Produktübersicht:")
for p in model.load_products():
    print(f"  {p.artikel_nr}  {p.bezeichnung:30} {p.bestand_text:>10} {p.preis_text:>9}")

print("\nAbgang von 5 Stk Vollmilch (MOL-0001):")
produkt = model.change_stock("MOL-0001", "ABGANG", 5, grund="Regalbefüllung")
print(f"  neuer Bestand: {produkt.bestand_text}")

print("\nAbgang von 999 Stk (muss scheitern):")
try:
    model.change_stock("MOL-0001", "ABGANG", 999, grund="Bruch")
except ModelError as fehler:
    print(f"  Fehler {fehler.code}: {fehler.meldung}")

print("\nUnter Mindestbestand:")
for p in model.evaluate(MindestbestandStrategie()):
    print(f"  {p.bezeichnung}: {p.bestand_text} (Minimum {p.mindestbestand_text})")

print(f"\nWarenwert gesamt: {cent_zu_text(model.evaluate(WarenwertStrategie()))}")
model.close()
