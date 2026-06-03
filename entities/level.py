"""
entities/level.py

Ce module définit le niveau du jeu.

Responsabilité :
- créer les plateformes ;
- créer les pièces ;
- créer les ennemis ;
- créer le drapeau de fin ;
- réinitialiser le niveau si nécessaire.

Le niveau contient les objets du jeu,
mais il ne gère pas directement leur affichage.
"""

import pygame

from entities.coin import Coin
from entities.enemy import Enemy


class Level:
    """
    Représente un niveau complet du jeu.
    """

    def __init__(self):
        """
        Initialise le niveau.

        Les objets sont créés via la méthode reset().
        """

        self.platforms = []
        self.coins = []
        self.enemies = []
        self.finish_flag = None

        self.reset()

    def reset(self):
        """
        Réinitialise tout le contenu du niveau.

        Cette méthode sera utilisée au début du jeu
        et lorsqu'on recommence la partie.
        """

        self._create_platforms()
        self._create_coins()
        self._create_enemies()
        self._create_finish_flag()

    def _create_platforms(self):
        """
        Crée les plateformes du niveau.

        Les plateformes sont de simples rectangles Pygame.
        """

        self.platforms = [
            # Sol principal avec quelques trous.
            pygame.Rect(0, 540, 760, 60),
            pygame.Rect(860, 540, 620, 60),
            pygame.Rect(1580, 540, 720, 60),
            pygame.Rect(2400, 540, 1000, 60),

            # Plateformes suspendues.
            pygame.Rect(280, 430, 180, 28),
            pygame.Rect(580, 350, 160, 28),
            pygame.Rect(940, 440, 180, 28),
            pygame.Rect(1230, 360, 200, 28),
            pygame.Rect(1710, 430, 180, 28),
            pygame.Rect(2010, 340, 170, 28),
            pygame.Rect(2300, 450, 180, 28),
            pygame.Rect(2670, 370, 220, 28),
            pygame.Rect(3020, 450, 180, 28),
        ]

    def _create_coins(self):
        """
        Crée les pièces collectables du niveau.
        """

        self.coins = [
            Coin(330, 390),
            Coin(390, 390),
            Coin(620, 310),
            Coin(680, 310),
            Coin(980, 400),
            Coin(1040, 400),
            Coin(1280, 320),
            Coin(1360, 320),
            Coin(1760, 390),
            Coin(2070, 300),
            Coin(2350, 410),
            Coin(2730, 330),
            Coin(2820, 330),
            Coin(3080, 410),
        ]

    def _create_enemies(self):
        """
        Crée les ennemis du niveau.
        """

        self.enemies = [
            Enemy(600, 502, 480, 740),
            Enemy(1030, 502, 900, 1430),
            Enemy(1770, 502, 1600, 2260),
            Enemy(2600, 502, 2450, 3100),
        ]

    def _create_finish_flag(self):
        """
        Crée le drapeau de fin du niveau.

        Lorsque le joueur touche ce rectangle,
        le niveau est considéré comme terminé.
        """

        self.finish_flag = pygame.Rect(3280, 390, 40, 150)

    def update_enemies(self):
        """
        Met à jour tous les ennemis actifs du niveau.
        """

        for enemy in self.enemies:
            enemy.update()

    def remove_inactive_enemies(self):
        """
        Supprime de la liste les ennemis désactivés.
        """

        self.enemies = [
            enemy for enemy in self.enemies
            if enemy.active
        ]

    def remove_collected_coins(self):
        """
        Supprime de la liste les pièces déjà collectées.
        """

        self.coins = [
            coin for coin in self.coins
            if not coin.collected
        ]