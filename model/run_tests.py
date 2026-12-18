import os
import sys
import unittest

ORDNER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ORDNER)

if __name__ == "__main__":
    from datenbank_anlegen import datenbank_befuellen
    datenbank_befuellen()
    tests = unittest.TestLoader().discover(os.path.join(ORDNER, "tests"), top_level_dir=ORDNER)
    ergebnis = unittest.TextTestRunner(verbosity=2).run(tests)
    sys.exit(0 if ergebnis.wasSuccessful() else 1)
