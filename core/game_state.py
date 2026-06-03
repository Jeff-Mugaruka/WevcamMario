"""
core/game_state.py

Ce module définit les différents états possibles du jeu.

Au lieu d'utiliser plusieurs variables comme :
    game_over = False
    victory = False
    paused = False

On utilise une seule variable d'état :
    GameState.RUNNING
    GameState.PAUSED
    GameState.GAME_OVER
    GameState.VICTORY
"""

from enum import Enum, auto


class GameState(Enum):
    """
    Enumération représentant l'état courant du jeu.
    """

    # Le jeu est en cours.
    RUNNING = auto()

    # Le jeu est en pause.
    PAUSED = auto()

    # Le joueur a perdu.
    GAME_OVER = auto()

    # Le joueur a terminé le niveau.
    VICTORY = auto()

    # Le joueur demande la fermeture du jeu.
    QUIT = auto()