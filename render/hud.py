"""
render/hud.py

Ce module affiche les informations textuelles du jeu.

Responsabilité :
- afficher le score ;
- afficher les vies ;
- afficher la commande actuelle ;
- afficher l'état de la webcam ;
- afficher l'état du pouce, de l'index et du petit doigt.

Le HUD ne modifie pas le jeu.
Il se contente d'afficher des informations utiles.
"""

import pygame

from config import settings


class HUD:
    """
    Affichage des informations de jeu.
    """

    def __init__(self):
        """
        Initialise les polices utilisées dans le HUD.
        """

        self.main_font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 24)

    def _draw_text(self, screen, text, x, y, font=None, color=None):
        """
        Méthode utilitaire pour dessiner du texte.

        Paramètres :
            screen :
                surface Pygame.

            text :
                texte à afficher.

            x, y :
                position du texte.

            font :
                police utilisée.

            color :
                couleur du texte.
        """

        if font is None:
            font = self.main_font

        if color is None:
            color = settings.BLACK

        surface = font.render(text, True, color)
        screen.blit(surface, (x, y))

    def draw(self, screen, player, command, game_state, finger_state, hand_available):
        """
        Dessine le HUD complet.

        Paramètres :
            player :
                joueur courant.

            command :
                commande finale fusionnée.

            game_state :
                état courant du jeu.

            finger_state :
                état des doigts retourné par HandController.
                Peut être None si la webcam est indisponible.

            hand_available :
                booléen indiquant si la webcam/MediaPipe est disponible.
        """

        # Fond léger pour améliorer la lisibilité.
        pygame.draw.rect(
            screen,
            settings.WHITE,
            (15, 15, 420, 155),
            border_radius=8
        )

        pygame.draw.rect(
            screen,
            settings.GRAY,
            (15, 15, 420, 155),
            2,
            border_radius=8
        )

        # Score et vies.
        self._draw_text(
            screen,
            f"Score : {player.score}    Vies : {player.lives}",
            30,
            30
        )

        # État du jeu.
        self._draw_text(
            screen,
            f"Etat : {game_state.name}",
            30,
            58
        )

        # Commande finale.
        self._draw_text(
            screen,
            f"Commande : {command.label}",
            30,
            86
        )

        # État webcam.
        webcam_text = "Webcam : active" if hand_available else "Webcam : indisponible"

        self._draw_text(
            screen,
            webcam_text,
            30,
            114,
            font=self.small_font
        )

        # État des doigts.
        if finger_state is not None:
            fingers_text = (
                f"Pouce={finger_state.thumb_extended} | "
                f"Index={finger_state.index_extended} | "
                f"Petit={finger_state.pinky_extended}"
            )
        else:
            fingers_text = "Doigts : non disponibles"

        self._draw_text(
            screen,
            fingers_text,
            30,
            140,
            font=self.small_font
        )

        # Aide clavier.
        self._draw_text(
            screen,
            "Clavier : A/Gauche, D/Droite, Espace, R, P, ESC",
            30,
            settings.SCREEN_HEIGHT - 35,
            font=self.small_font
        )