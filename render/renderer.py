"""
render/renderer.py

Ce module est responsable de l'affichage graphique du jeu.

Responsabilité :
- dessiner l'arrière-plan ;
- dessiner les plateformes ;
- dessiner le joueur ;
- dessiner les ennemis ;
- dessiner les pièces ;
- dessiner le drapeau de fin ;
- afficher les messages de victoire ou de défaite.

Ce module ne gère pas la logique du jeu.
Il ne modifie pas les positions.
Il se contente de dessiner les objets existants.
"""

import pygame

from config import settings


class Renderer:
    """
    Classe responsable du rendu graphique du jeu.
    """

    def __init__(self):
        """
        Initialise le renderer.

        Pour l'instant, il n'y a pas d'images externes.
        Les objets sont dessinés avec des formes simples Pygame.
        """

        pass

    def draw_background(self, screen, camera_x):
        """
        Dessine l'arrière-plan du niveau.

        Paramètres :
            screen :
                surface principale Pygame.

            camera_x :
                décalage horizontal de la caméra.
        """

        # Couleur du ciel.
        screen.fill(settings.SKY)

        # Soleil fixe à l'écran.
        pygame.draw.circle(
            screen,
            (255, 240, 120),
            (850, 90),
            45
        )

        # Nuages avec léger effet de parallaxe.
        # Ils bougent plus lentement que le niveau.
        cloud_offset = int(camera_x * 0.25)

        clouds = [
            (180, 110),
            (600, 80),
            (1150, 130),
            (1700, 90),
            (2300, 120),
            (2900, 80)
        ]

        for x, y in clouds:
            sx = x - cloud_offset

            pygame.draw.circle(screen, settings.WHITE, (sx, y), 25)
            pygame.draw.circle(screen, settings.WHITE, (sx + 30, y + 5), 30)
            pygame.draw.circle(screen, settings.WHITE, (sx + 65, y), 25)
            pygame.draw.rect(screen, settings.WHITE, (sx, y, 70, 25))

    def draw_platforms(self, screen, platforms, camera_x):
        """
        Dessine les plateformes du niveau.
        """

        for platform in platforms:
            # Rectangle visible après application du décalage caméra.
            visible_rect = pygame.Rect(
                platform.x - camera_x,
                platform.y,
                platform.width,
                platform.height
            )

            # Corps de la plateforme.
            pygame.draw.rect(screen, settings.BROWN, visible_rect)

            # Herbe sur le haut de la plateforme.
            grass_rect = pygame.Rect(
                platform.x - camera_x,
                platform.y,
                platform.width,
                10
            )

            pygame.draw.rect(screen, settings.GREEN, grass_rect)

            # Ligne de relief.
            pygame.draw.line(
                screen,
                settings.DARK_GREEN,
                (platform.x - camera_x, platform.y + 10),
                (platform.x - camera_x + platform.width, platform.y + 10),
                2
            )

    def draw_player(self, screen, player, camera_x):
        """
        Dessine le joueur.

        Le joueur est représenté par un personnage simple.
        """

        x = player.rect.x - camera_x
        y = player.rect.y

        # Corps.
        pygame.draw.rect(
            screen,
            settings.BLUE,
            (x, y, player.rect.width, player.rect.height),
            border_radius=8
        )

        # Tête.
        pygame.draw.circle(
            screen,
            settings.ORANGE,
            (x + 21, y + 10),
            14
        )

        # Jambes.
        pygame.draw.rect(
            screen,
            settings.PURPLE,
            (x + 6, y + 38, 10, 16)
        )

        pygame.draw.rect(
            screen,
            settings.PURPLE,
            (x + 26, y + 38, 10, 16)
        )

    def draw_enemies(self, screen, enemies, camera_x):
        """
        Dessine les ennemis actifs.
        """

        for enemy in enemies:
            if not enemy.active:
                continue

            x = enemy.rect.x - camera_x
            y = enemy.rect.y

            # Corps de l'ennemi.
            pygame.draw.rect(
                screen,
                settings.RED,
                (x, y, enemy.rect.width, enemy.rect.height),
                border_radius=10
            )

            # Yeux.
            pygame.draw.circle(screen, settings.WHITE, (x + 12, y + 12), 5)
            pygame.draw.circle(screen, settings.WHITE, (x + 28, y + 12), 5)

            pygame.draw.circle(screen, settings.BLACK, (x + 12, y + 12), 2)
            pygame.draw.circle(screen, settings.BLACK, (x + 28, y + 12), 2)

    def draw_coins(self, screen, coins, camera_x):
        """
        Dessine les pièces non collectées.
        """

        for coin in coins:
            if coin.collected:
                continue

            center_x = coin.rect.centerx - camera_x
            center_y = coin.rect.centery

            pygame.draw.circle(
                screen,
                settings.YELLOW,
                (center_x, center_y),
                12
            )

            pygame.draw.circle(
                screen,
                settings.WHITE,
                (center_x, center_y),
                6,
                2
            )

    def draw_finish_flag(self, screen, finish_flag, camera_x):
        """
        Dessine le drapeau de fin du niveau.
        """

        pole_x = finish_flag.x - camera_x + 10
        pole_y = finish_flag.y

        # Mât.
        pygame.draw.rect(
            screen,
            settings.WHITE,
            (pole_x, pole_y, 8, finish_flag.height)
        )

        # Drapeau.
        pygame.draw.polygon(
            screen,
            settings.RED,
            [
                (pole_x + 8, pole_y),
                (pole_x + 80, pole_y + 25),
                (pole_x + 8, pole_y + 50)
            ]
        )

    def draw_message(self, screen, title, subtitle):
        """
        Dessine un message central avec un fond semi-transparent.

        Utilisé pour :
        - GAME OVER ;
        - VICTOIRE ;
        - PAUSE.
        """

        overlay = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )

        overlay.set_alpha(180)
        overlay.fill(settings.BLACK)

        screen.blit(overlay, (0, 0))

        title_font = pygame.font.Font(None, 72)
        subtitle_font = pygame.font.Font(None, 34)

        title_surface = title_font.render(
            title,
            True,
            settings.WHITE
        )

        subtitle_surface = subtitle_font.render(
            subtitle,
            True,
            settings.WHITE
        )

        screen.blit(
            title_surface,
            (
                settings.SCREEN_WIDTH // 2 - title_surface.get_width() // 2,
                settings.SCREEN_HEIGHT // 2 - 70
            )
        )

        screen.blit(
            subtitle_surface,
            (
                settings.SCREEN_WIDTH // 2 - subtitle_surface.get_width() // 2,
                settings.SCREEN_HEIGHT // 2 + 10
            )
        )

    def draw_world(self, screen, level, player, camera_x):
        """
        Dessine tout le monde du jeu.

        Ordre d'affichage :
        1. arrière-plan ;
        2. plateformes ;
        3. pièces ;
        4. ennemis ;
        5. drapeau ;
        6. joueur.
        """

        self.draw_background(screen, camera_x)
        self.draw_platforms(screen, level.platforms, camera_x)
        self.draw_coins(screen, level.coins, camera_x)
        self.draw_enemies(screen, level.enemies, camera_x)
        self.draw_finish_flag(screen, level.finish_flag, camera_x)
        self.draw_player(screen, player, camera_x)