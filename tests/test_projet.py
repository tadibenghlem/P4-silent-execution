import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from calculatrice import calculer
from simulation import Simulation


def charger(nom):
    return Simulation.depuis_fichier(RACINE / "scenarios" / f"{nom}.json")


class TestCalculatrice(unittest.TestCase):
    def test_priorites(self):
        self.assertEqual(calculer("2+3*4"), 14)
        self.assertEqual(calculer("(2+3)*4"), 20)

    def test_refus(self):
        for expression in ("1/0", "__import__('os')", "2**99", "", "abc"):
            with self.assertRaises(ValueError):
                calculer(expression)


class TestSimulation(unittest.TestCase):
    def test_categorie_absente(self):
        comptes = charger("scenario2_sans_cookies").lire_profil()
        self.assertEqual(comptes, {"identifiants": 1, "cookies": 0, "historique": 2})

    def test_double_blocage(self):
        s = charger("cas_F01")
        self.assertEqual(s.lancer_incident(), (2, 1))
        self.assertEqual(s.compteurs(), {"disponible": 0, "bloqué": 1})
        self.assertEqual(s.restaurer_tout(), 1)
        self.assertTrue(s.etat_initial_retrouve())

    def test_tous_les_fichiers(self):
        s = charger("scenario1")
        self.assertEqual(s.lancer_incident(), (3, 3))
        self.assertEqual(s.restaurer_tout(), 3)

    def test_profil_invalide(self):
        with self.assertRaises(ValueError):
            Simulation({"nom": "x", "profil": {"cookies": None}, "fichiers": []})

    def test_identifiant_inconnu(self):
        s = charger("cas_F01")
        self.assertFalse(s.bloquer("F99"))
        self.assertIn("inconnu", s.journal[-1]["resultat"])


if __name__ == "__main__":
    unittest.main()
