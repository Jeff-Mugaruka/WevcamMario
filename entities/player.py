"""
entities/player.py

Ce module définit le joueur principal du jeu.

Responsabilité :
- stocker la position du joueur ;
- gérer sa vitesse horizontale et verticale ;
- appliquer les commandes reçues ;
- gérer les vies et le score.

Important :
Le joueur ne connaît ni le clavier, ni MediaPipe, ni la webcam.
Il reçoit seulement un objet Command.
"""

import pygame

from config import settings
from controls.command import Command


class Player:
    """
    Représente le personnage principal du jeu.
    """

    def __init__(self):
        """
        Initialise le joueur avec sa position de départ,
        sa taille, sa vitesse, ses vies et son score.
        """

        # Position initiale du joueur.
        self.start_x = settings.PLAYER_START_X
        self.start_y = settings.PLAYER_START_Y

        # Rectangle Pygame représentant la zone physique du joueur.
        # Ce rectangle servira pour les collisions.
        self.rect = pygame.Rect(
            self.start_x,
            self.start_y,
            settings.PLAYER_WIDTH,
            settings.PLAYER_HEIGHT
        )

        # Vitesse horizontale.
        self.vx = 0

        # Vitesse verticale.
        self.vy = 0

        # Indique si le joueur touche le sol ou une plateforme.
        self.on_ground = False

        # Score du joueur.
        self.score = 0

        # Nombre de vies restantes.
        self.lives = settings.PLAYER_INITIAL_LIVES

    def reset_position(self):
        """
        Replace le joueur à sa position initiale.

        Cette méthode est appelée lorsque le joueur perd une vie
        mais qu'il n'est pas encore en game over.
        """

        self.rect.x = self.start_x
        self.rect.y = self.start_y

        self.vx = 0
        self.vy = 0

        self.on_ground = False

    def reset_full(self):
        """
        Réinitialise complètement le joueur.

        Cette méthode sera utilisée lors du redémarrage complet du niveau.
        """

        self.reset_position()

        self.score = 0
        self.lives = settings.PLAYER_INITIAL_LIVES

    def apply_command(self, command: Command):
        """
        Applique une commande abstraite au joueur.

        Paramètre :
            command :
                objet Command contenant les intentions du joueur :
                gauche, droite, saut, etc.
        """

        # ----------------------------------------------------
        # Déplacement horizontal
        # ----------------------------------------------------

        self.vx = 0

        if command.left:
            self.vx = -settings.PLAYER_SPEED

        elif command.right:
            self.vx = settings.PLAYER_SPEED

        # ----------------------------------------------------
        # Saut
        # ----------------------------------------------------
        # Le saut est accepté uniquement si le joueur est au sol.
        # Cela évite le double saut involontaire.

        if command.jump and self.on_ground:
            self.vy = settings.PLAYER_JUMP_FORCE
            self.on_ground = False

    def apply_gravity(self):
        """
        Applique la gravité au joueur.

        Dans Pygame, l'axe Y augmente vers le bas.
        Donc une vitesse verticale positive fait tomber le joueur.
        """

        self.vy += settings.GRAVITY

        # On limite la vitesse maximale de chute.
        if self.vy > settings.MAX_FALL_SPEED:
            self.vy = settings.MAX_FALL_SPEED

    def lose_life(self):
        """
        Retire une vie au joueur.

        Retour :
            bool :
                True si le joueur n'a plus de vie.
                False sinon.
        """

        self.lives -= 1

        return self.lives <= 0

    def add_score(self, points):
        """
        Ajoute des points au score du joueur.

        Paramètre :
            points :
                nombre de points à ajouter.
        """

        self.score += points