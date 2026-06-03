"""
main.py

Point d'entrée principal du projet WebcamMario.

Ce fichier doit rester très simple.
Il crée une instance de Game et lance la boucle principale.

Toute la logique du jeu se trouve dans core/game.py.
"""

from core.game import Game


def main():
    """
    Lance le jeu.
    """

    game = Game()
    game.run()


if __name__ == "__main__":
    main()