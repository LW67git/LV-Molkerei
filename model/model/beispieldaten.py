from datetime import date, timedelta

# Bezeichnung, Kategorie, Preis (Cent), Einheit, Mindestbestand, Bestand, MHD in Tagen
PRODUKTE = [
    ("Vollmilch 3,5 % 1 l",        "Milch",          129, "Stk", 20, 40, 7),
    ("H-Milch 1,5 % 1 l",          "Milch",          115, "Stk", 20, 60, 90),
    ("Bio-Heumilch 1 l",           "Milch",          169, "Stk", 15, 8, 6),    # unter Mindestbestand
    ("Fruchtjoghurt Erdbeere 250 g", "Joghurt",       89, "Stk", 24, 48, 14),
    ("Naturjoghurt 500 g",         "Joghurt",        119, "Stk", 12, 30, 18),
    ("Griechischer Joghurt 400 g", "Joghurt",        229, "Stk", 10, 4, 20),   # unter Mindestbestand
    ("Bergkäse am Stück",          "Käse",          1990, "kg",   2, 5.5, 60),
    ("Gouda jung am Stück",        "Käse",          1290, "kg",   3, 7.25, 45),
    ("Mozzarella 125 g",           "Käse",           119, "Stk", 20, 35, 21),
    ("Teebutter 250 g",            "Butter",         299, "Stk", 15, 25, 40),
    ("Bio-Butter 250 g",           "Butter",         349, "Stk", 10, 3, 40),   # unter Mindestbestand
    ("Schlagobers 36 % 250 ml",    "Rahm und Obers", 189, "Stk", 12, 20, 12),
    ("Sauerrahm 250 g",            "Rahm und Obers", 109, "Stk", 10, 15, 16),
    ("Topfen 20 % lose",           "Topfen",         690, "kg",   2, 4, 10),
    ("Magertopfen 250 g",          "Topfen",          99, "Stk", 10, 22, 15),
]


def beispieldaten_laden(model):
    """Lädt die Beispieldaten in eine leere Datenbank."""
    if model.load_products(nur_aktive=False):
        return False

    for name, kategorie, preis, einheit, mindest, bestand, mhd_tage in PRODUKTE:
        produkt = model.add_product({
            "bezeichnung": name,
            "kategorie": kategorie,
            "preis_cent": preis,
            "einheit": einheit,
            "mindestbestand": mindest,
        })
        mhd = date.today() + timedelta(days=mhd_tage)
        model.change_stock(produkt.artikel_nr, "ZUGANG", bestand, mhd=mhd, grund="Erstbestand")
    return True
