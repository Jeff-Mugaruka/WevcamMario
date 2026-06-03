"""
entities/enemy.py

Ce module définit les ennemis du jeu.

Responsabilité :
- stocker la position de l'ennemi ;
- gérer son déplacement automatique ;
- définir sa zone de patrouille.

L'ennemi ne gère pas lui-même la collision avec le joueur.
Les collisions sont gérées dans physics/collision.py.
"""

import pygame


class Enemy:
    """
    Représente un ennemi qui se déplace horizontalement.
    """

    def __init__(self, x, y, min_x, max_x, speed=2):
        """
        Initialise un ennemi.

        Paramètres :
            x, y :
                position initiale de l'ennemi.

            min_x :
                limite gauche de sa patrouille.

            max_x :
                limite droite de sa patrouille.

            speed :
                vitesse horizontale de l'ennemi.
        """

        # Rectangle physique de l'ennemi.
        self.rect = pygame.Rect(x, y, 40, 38)

        # Limites de déplacement.
        self.min_x = min_x
        self.max_x = max_x

        # Vitesse horizontale.
        self.speed = speed

        # Indique si l'ennemi est actif.
        self.active = True

    def update(self):
        """
        Met à jour la position de l'ennemi.

        L'ennemi fait des allers-retours entre min_x et max_x.
        """

        if not self.active:
            return

        self.rect.x += self.speed

        # Si l'ennemi atteint la limite gauche,
        # il repart vers la droite.
        if self.rect.left <= self.min_x:
            self.rect.left = self.min_x
            self.speed *= -1

        # Si l'ennemi atteint la limite droite,
        # il repart vers la gauche.
        if self.rect.right >= self.max_x:
            self.rect.right = self.max_x
            self.speed *= -1

    def deactivate(self):
        """
        Désactive l'ennemi.

        Cette méthode est appelée lorsque le joueur l'élimine.
        """

        self.active = False