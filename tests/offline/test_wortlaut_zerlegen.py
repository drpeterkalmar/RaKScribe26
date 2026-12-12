"""Wortlaut-Jahresauswertung (wortlaut-jahresauswertung-n1): lokale Zerlegung ohne KI/Netz."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "wortlaut"))
import zerlegen as Z  # noqa: E402


class TestZerlegen(unittest.TestCase):
    def test_saetze_abkuerzungen(self):
        s = Z.saetze("Die V. poplitea regelrecht. Z.n. Varizen-OP bzw. Crossektomie. Spalt 3.5 mm weit.")
        self.assertEqual(s, ["Die V. poplitea regelrecht.", "Z.n. Varizen-OP bzw. Crossektomie.", "Spalt 3.5 mm weit."])

    def test_nummer_weg(self):
        self.assertEqual(Z.saetze("2. Geringe Gonarthrose rechts."), ["Geringe Gonarthrose rechts."])

    def test_schablone_platzhalter(self):
        a = Z.schablone("Geringe Osteochondrose L4/L5 rechts mit 7 mm.")
        b = Z.schablone("Mäßiggradige Osteochondrose L5/S1 links mit 12,5 mm.")
        self.assertEqual(a, b)
        self.assertIn("<grad>", a)
        self.assertIn("<höhe>", a)
        self.assertIn("<seite>", a)

    def test_titel_und_region(self):
        self.assertTrue(Z.ist_titel("Kniegelenk rechts"))
        self.assertTrue(Z.ist_titel("Hände beidseits"))
        self.assertTrue(Z.ist_titel("LWS mit Funktionsaufnahmen."))
        self.assertFalse(Z.ist_titel("LWS unauffällig."))
        self.assertFalse(Z.ist_titel("Rechts:"))
        self.assertEqual(Z.region_von("Mammographie beidseits – Screening"), "Mammo")
        self.assertEqual(Z.region_von("Thorax pa/seitlich"), "Thorax")
        self.assertEqual(Z.region_von("Brustbein seitlich"), "Thorax")
        self.assertEqual(Z.region_von("Füße beidseits"), "Fuß")

    def test_abschnitte_ergebnis_verteilen(self):
        rec = {"z": ["Kniegelenk rechts", "Geringe Gonarthrose.", "LWS ap/seitlich", "Osteochondrose L4/L5.",
                     "Ergebnis:", "Geringe Gonarthrose rechts.", "Osteochondrose L4/L5."]}
        t = Z.abschnitte(rec)
        self.assertEqual([x["region"] for x in t], ["Knie", "LWS"])
        self.assertEqual(t[0]["e"], ["Geringe Gonarthrose rechts."])
        self.assertEqual(t[1]["e"], ["Osteochondrose L4/L5."])

    def test_vertreter(self):
        self.assertEqual(Z.befunder({"dd": "rg"}), ("rg", ""))
        self.assertEqual(Z.befunder({"dd": "ben17"})[1], "Vertreter (ben17)")

    def test_normalsaetze_aus_vorlagen(self):
        n = Z.normalsaetze()
        self.assertGreater(len(n), 500)


if __name__ == "__main__":
    unittest.main()
