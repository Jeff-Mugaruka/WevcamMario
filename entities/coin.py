"""
entities/coin.py

Ce module définit les pièces collectables du jeu.

Responsabilité :
- stocker la position d'une pièce ;
- stocker sa valeur en points ;
- indiquer si elle a été collectée.

La pièce ne vérifie pas elle-même la collision avec le joueur.
Cette responsabilité appartient au module physics/collision.py.
"""

import pygame


class Coin:
    """
    Représente une pièce collectable.
    """

    def __init__(self, x, y, value=10):
        """
        Initialise une pièce.

        Paramètres :
            x, y :
                position de la pièce dans le niveau.

            value :
                nombre de points gagnés lorsque le joueur la collecte.
        """

        # Rectangle de collision de la pièce.
        self.rect = pygame.Rect(x, y, 24, 24)

        # Valeur en points.
        self.value = value

        # Indique si la pièce a déjà été collectée.
        self.collected = False

    def collect(self):
        """
        Marque la pièce comme collectée.

        Retour :
            int :
                nombre de points rapportés par la pièce.
        """

        self.collected = True

        return self.value