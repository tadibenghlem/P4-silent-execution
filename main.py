"""Interface Tkinter : une calculatrice et le panneau de simulation."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from calculatrice import calculer
from simulation import Simulation

DOSSIER = Path(__file__).resolve().parent / "scenarios"


class Application:
    def __init__(self, racine):
        self.racine = racine
        self.simulation = None
        racine.title("Silent Execution - SIMULATION (données fictives)")
        self._creer_calculatrice()
        self._creer_panneau()
        self.charger(DOSSIER / "scenario1.json")

    def _creer_calculatrice(self):
        cadre = tk.LabelFrame(self.racine, text="Calculatrice", padx=8, pady=8)
        cadre.grid(row=0, column=0, sticky="n", padx=8, pady=8)
        self.ecran = tk.Entry(cadre, width=18, font=("Consolas", 18), justify="right")
        self.ecran.grid(row=0, column=0, columnspan=4, pady=(0, 8))
        self.ecran.bind("<Return>", lambda _: self.appuyer("="))
        touches = ["7 8 9 /", "4 5 6 *", "1 2 3 -", "0 . = +", "( ) C ←"]
        for ligne, rangee in enumerate(touches, start=1):
            for colonne, touche in enumerate(rangee.split()):
                tk.Button(cadre, text=touche, width=4, height=2,
                          command=lambda t=touche: self.appuyer(t)).grid(row=ligne, column=colonne)

    def appuyer(self, touche):
        texte = self.ecran.get()
        if touche == "C":
            texte = ""
        elif touche == "←":
            texte = texte[:-1]
        elif touche == "=":
            try:
                texte = f"{calculer(texte):.10g}"
            except (ValueError, OverflowError):
                texte = "Erreur"
        else:
            texte = ("" if texte == "Erreur" else texte) + touche
        self.ecran.delete(0, tk.END)
        self.ecran.insert(0, texte)

    def _creer_panneau(self):
        cadre = tk.LabelFrame(self.racine, text="Simulation d'incident (fictive)", padx=8, pady=8)
        cadre.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        barre = tk.Frame(cadre)
        barre.pack(fill="x")
        for texte, action in [("Charger un scénario", self.choisir), ("1. Lire le profil", self.lire),
                              ("2. Lancer l'incident", self.incident), ("3. Restaurer", self.restaurer),
                              ("Exporter le journal", self.exporter)]:
            tk.Button(barre, text=texte, command=action).pack(side="left", padx=2)
        self.infos = tk.Label(cadre, justify="left", anchor="w", font=("Consolas", 11))
        self.infos.pack(fill="x", pady=6)
        self.zone = ScrolledText(cadre, width=100, height=22, font=("Consolas", 9))
        self.zone.pack(fill="both", expand=True)
        self.message = ""

    def charger(self, chemin):
        try:
            self.simulation = Simulation.depuis_fichier(chemin)
        except (OSError, ValueError, KeyError, TypeError) as erreur:
            messagebox.showerror("Scénario invalide", str(erreur))
            return
        self.message = "Profil : pas encore lu"
        self.afficher()

    def choisir(self):
        chemin = filedialog.askopenfilename(initialdir=DOSSIER, filetypes=[("Scénario JSON", "*.json")])
        if chemin:
            self.charger(chemin)

    def lire(self):
        comptes = self.simulation.lire_profil()
        self.message = "Profil : " + ", ".join(f"{c} = {n}" for c, n in comptes.items())
        self.afficher()

    def incident(self):
        tentatives, changements = self.simulation.lancer_incident()
        self.message = f"Incident : {tentatives} tentative(s), {changements} changement(s) réel(s)"
        self.afficher()

    def restaurer(self):
        changements = self.simulation.restaurer_tout()
        retour = "OUI" if self.simulation.etat_initial_retrouve() else "NON"
        self.message = f"Restauration : {changements} fichier(s), état initial retrouvé : {retour}"
        self.afficher()

    def exporter(self):
        chemin = filedialog.asksaveasfilename(defaultextension=".log", initialfile="journal.log")
        if chemin:
            self.simulation.exporter(chemin)

    def afficher(self):
        c = self.simulation.compteurs()
        fichiers = "\n".join(f"  {i}  {f['nom']:<22} {f['etat']}"
                             for i, f in self.simulation.registre.items())
        self.infos.config(text=f"Scénario : {self.simulation.nom}\n{self.message}\n"
                               f"Disponibles : {c['disponible']}   Bloqués : {c['bloqué']}\n{fichiers}")
        self.zone.delete("1.0", tk.END)
        self.zone.insert("1.0", "\n".join(self.simulation.lignes_journal()))
        self.zone.see(tk.END)


if __name__ == "__main__":
    fenetre = tk.Tk()
    Application(fenetre)
    fenetre.mainloop()
