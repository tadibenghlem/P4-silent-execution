# P4 - Silent Execution (simulation d'un rançongiciel)

Calculatrice Python qui rejoue un incident **simulé**. Toutes les données sont
inventées. Aucun vrai fichier n'est lu, chiffré ni modifié : les « fichiers »
sont des entrées d'un dictionnaire en mémoire.

## Installation
Python 3.10 ou plus récent avec Tkinter (inclus sous Windows et macOS ;
sous Ubuntu : `sudo apt install python3-tk`). Aucune bibliothèque à installer.

## Lancement
    python main.py

## Tests
    python -m unittest discover -s tests -v

## Démonstration
1. Le scénario 1 est chargé au démarrage.
2. « Lire le profil » : identifiants 2, cookies 3, historique 4.
3. « Lancer l'incident » : 3 fichiers disponibles puis 3 bloqués.
4. « Restaurer » : retour à 3 disponibles.
5. Charger `scenarios/scenario2_sans_cookies.json` : identifiants 1,
   cookies 0 (absents), historique 2 ; 2 tentatives sur F01, 1 changement réel.

`scenarios/cas_F01.json` reproduit la vérification complémentaire du sujet.
Exemple de journal : `exemples/journal_exemple.log`.

## Organisation
| Fichier | Rôle |
|---|---|
| `calculatrice.py` | Calcul sûr avec `ast` (sans `eval`) |
| `simulation.py` | Registre en mémoire, profil, blocage, restauration, journal |
| `main.py` | Interface Tkinter |
| `scenarios/` | Scénarios fictifs (JSON) |
| `tests/` | Tests automatiques |

## Décision importante
Le nombre de fichiers bloqués est calculé à partir des états du registre, pas
du nombre de tentatives. Bloquer deux fois F01 donne un seul fichier bloqué ;
la seconde tentative reste visible dans le journal (« aucun changement »).

## Limites
Simulation pédagogique : pas de chiffrement ni de propagation. Le journal est
en mémoire jusqu'à son export et repart de zéro à chaque chargement.

## Aide extérieure
Le code, les scénarios, les tests, ce README et le script de la vidéo ont été
rédigés avec l'aide d'une IA (Claude, d'Anthropic).
