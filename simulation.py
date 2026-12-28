"""Simulation d'un rançongiciel : tout est fictif et reste en mémoire.

Aucun vrai fichier n'est lu, chiffré ou modifié. Un « fichier » est une
entrée d'un dictionnaire avec un état : disponible ou bloqué.
"""
import json
from datetime import datetime

DISPONIBLE = "disponible"
BLOQUE = "bloqué"
CATEGORIES = ("identifiants", "cookies", "historique")


class Simulation:
    def __init__(self, scenario):
        self.nom = scenario["nom"]
        self.profil = scenario.get("profil", {})
        if not isinstance(self.profil, dict) or not all(
                isinstance(entrees, list) for entrees in self.profil.values()):
            raise ValueError("Le profil doit contenir une liste par catégorie")
        # Registre en mémoire : identifiant -> nom et état
        self.registre = {}
        for fichier in scenario["fichiers"]:
            identifiant = fichier["id"]
            if identifiant in self.registre:
                raise ValueError(f"Identifiant en double : {identifiant}")
            self.registre[identifiant] = {"nom": fichier["nom"], "etat": DISPONIBLE}
        # Liste des tentatives de blocage (un identifiant peut se répéter)
        self.tentatives = scenario.get("tentatives_blocage", list(self.registre))
        self.journal = []
        self.noter("chargement", "-", f"scénario « {self.nom} », {len(self.registre)} fichier(s)")

    @classmethod
    def depuis_fichier(cls, chemin):
        with open(chemin, encoding="utf-8") as f:
            return cls(json.load(f))

    def noter(self, action, identifiant, resultat):
        self.journal.append({
            "heure": datetime.now().isoformat(timespec="milliseconds"),
            "action": action,
            "id": identifiant,
            "resultat": resultat,
        })

    def lire_profil(self):
        """Compte les entrées de chaque catégorie (0 si elle est absente)."""
        comptes = {}
        for categorie in CATEGORIES:
            entrees = self.profil.get(categorie, [])
            comptes[categorie] = len(entrees)
            etat = f"{len(entrees)} entrée(s) traitée(s)" if categorie in self.profil \
                else "catégorie absente, 0 entrée"
            self.noter("lecture_profil", categorie, etat)
        return comptes

    def compteurs(self):
        """Compte les fichiers distincts selon leur état, pas les tentatives."""
        bloques = sum(1 for f in self.registre.values() if f["etat"] == BLOQUE)
        return {DISPONIBLE: len(self.registre) - bloques, BLOQUE: bloques}

    def _changer(self, action, identifiant, nouvel_etat):
        """Change un état et retourne True seulement s'il a réellement changé."""
        fichier = self.registre.get(identifiant)
        if fichier is None:
            self.noter(action, identifiant, "refusé : identifiant inconnu")
            return False
        ancien = fichier["etat"]
        if ancien == nouvel_etat:
            self.noter(action, identifiant, f"aucun changement : déjà {ancien}")
            return False
        fichier["etat"] = nouvel_etat
        self.noter(action, identifiant, f"{ancien} -> {nouvel_etat}")
        return True

    def bloquer(self, identifiant):
        return self._changer("blocage", identifiant, BLOQUE)

    def restaurer(self, identifiant):
        return self._changer("restauration", identifiant, DISPONIBLE)

    def _bilan(self, moment):
        c = self.compteurs()
        self.noter("compteurs", "-", f"{moment} : {c[DISPONIBLE]} disponible(s), {c[BLOQUE]} bloqué(s)")

    def lancer_incident(self):
        """Rejoue les tentatives. Retourne (tentatives, changements réels)."""
        self._bilan("avant incident")
        changements = sum(self.bloquer(i) for i in self.tentatives)
        self._bilan("après incident")
        self.noter("synthèse", "-", f"{len(self.tentatives)} tentative(s), {changements} changement(s) réel(s)")
        return len(self.tentatives), changements

    def restaurer_tout(self):
        changements = sum(self.restaurer(i) for i in self.registre)
        self._bilan("après restauration")
        return changements

    def etat_initial_retrouve(self):
        return all(f["etat"] == DISPONIBLE for f in self.registre.values())

    def lignes_journal(self):
        return [f"{e['heure']} | {e['action']:<14} | {e['id']:<12} | {e['resultat']}"
                for e in self.journal]

    def exporter(self, chemin):
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("\n".join(self.lignes_journal()) + "\n")
