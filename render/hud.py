"""
render/hud.py

Ce module affiche les informations textuelles du jeu.

Responsabilité :
- afficher le score ;
- afficher les vies ;
- afficher le chronomètre ;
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
        Dessine du texte sur l'écran.
        """

        if font is None:
            font = self.main_font

        if color is None:
            color = settings.BLACK

        surface = font.render(text, True, color)
        screen.blit(surface, (x, y))

    def _format_time(self, seconds):
        """
        Convertit un nombre de secondes en format MM:SS.

        Exemple :
            300 -> 05:00
            75  -> 01:15
            9   -> 00:09
        """

        seconds = max(0, int(seconds))

        minutes = seconds // 60
        remaining_seconds = seconds % 60

        return f"{minutes:02d}:{remaining_seconds:02d}"

    def draw(
        self,
        screen,
        player,
        command,
        game_state,
        finger_state,
        hand_available,
        remaining_time
    ):
        """
        Dessine le HUD complet.

        Paramètres :
            screen :
                surface Pygame sur laquelle afficher le HUD.

            player :
                joueur courant.

            command :
                commande finale fusionnée.

            game_state :
                état courant du jeu.

            finger_state :
                état des doigts retourné par HandController.

            hand_available :
                indique si la webcam/MediaPipe est disponible.

            remaining_time :
                temps restant en secondes.
        """

        # Fond blanc du HUD.
        pygame.draw.rect(
            screen,
            settings.WHITE,
            (15, 15, 455, 185),
            border_radius=8
        )

        # Bordure du HUD.
        pygame.draw.rect(
            screen,
            settings.GRAY,
            (15, 15, 455, 185),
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

        # Chronomètre.
        formatted_time = self._format_time(remaining_time)

        # Couleur rouge si le temps devient critique.
        time_color = settings.RED if remaining_time <= 30 else settings.BLACK

        self._draw_text(
            screen,
            f"Temps restant : {formatted_time}",
            30,
            58,
            color=time_color
        )

        # État du jeu.
        self._draw_text(
            screen,
            f"Etat : {game_state.name}",
            30,
            86
        )

        # Commande finale.
        self._draw_text(
            screen,
            f"Commande : {command.label}",
            30,
            114
        )

        # État de la webcam.
        webcam_text = "Webcam : active" if hand_available else "Webcam : indisponible"

        self._draw_text(
            screen,
            webcam_text,
            30,
            142,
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
            168,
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