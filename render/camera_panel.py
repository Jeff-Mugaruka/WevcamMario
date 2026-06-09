"""
render/camera_panel.py

Ce module affiche la webcam directement dans la fenêtre Pygame.

Responsabilité :
- recevoir la dernière image webcam ;
- dessiner les landmarks MediaPipe sur l'image ;
- convertir l'image OpenCV en surface Pygame ;
- afficher l'image dans un panneau à droite ;
- afficher un petit panneau noir avec les commandes détectées.
"""

import cv2
import pygame
import mediapipe as mp

from config import settings


class CameraPanel:
    """
    Panneau webcam intégré à la fenêtre principale Pygame.
    """

    def __init__(self):
        """
        Initialise le panneau caméra.
        """

        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 21)

        # Outils MediaPipe pour dessiner les landmarks.
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

    def _fit_rect(self, source_width, source_height, target_rect, margin=10):
        """
        Calcule un rectangle qui permet d'afficher une image
        dans une zone donnée sans déformation.

        Paramètres :
            source_width, source_height :
                dimensions de l'image source.

            target_rect :
                zone cible dans laquelle l'image doit rentrer.

            margin :
                marge intérieure.

        Retour :
            pygame.Rect :
                rectangle final d'affichage.
        """

        available_width = max(1, target_rect.width - margin * 2)
        available_height = max(1, target_rect.height - margin * 2)

        scale = min(
            available_width / source_width,
            available_height / source_height
        )

        new_width = int(source_width * scale)
        new_height = int(source_height * scale)

        x = target_rect.x + (target_rect.width - new_width) // 2
        y = target_rect.y + (target_rect.height - new_height) // 2

        return pygame.Rect(x, y, new_width, new_height)

    def _draw_text(self, screen, text, x, y, font=None, color=None):
        """
        Dessine un texte simple dans le panneau caméra.
        """

        if font is None:
            font = self.small_font

        if color is None:
            color = settings.WHITE

        surface = font.render(text, True, color)
        screen.blit(surface, (x, y))

    def _draw_command_overlay(self, screen, image_rect, finger_state, command):
        """
        Dessine un petit panneau noir en haut à droite de l'image webcam.

        Ce panneau remplace l'ancien grand panneau noir de la fenêtre OpenCV.
        """

        overlay_width = min(330, image_rect.width - 20)
        overlay_height = 118
        margin = 10

        overlay_x = image_rect.right - overlay_width - margin
        overlay_y = image_rect.top + margin

        # Surface transparente pour le fond noir.
        overlay = pygame.Surface(
            (overlay_width, overlay_height),
            pygame.SRCALPHA
        )

        # Noir semi-transparent.
        overlay.fill((0, 0, 0, 175))

        screen.blit(overlay, (overlay_x, overlay_y))

        # Bordure discrète.
        pygame.draw.rect(
            screen,
            (90, 90, 90),
            (overlay_x, overlay_y, overlay_width, overlay_height),
            1
        )

        text_x = overlay_x + 12
        y = overlay_y + 10
        gap = 25

        # Commande actuelle.
        self._draw_text(
            screen,
            f"Commande : {command.label}",
            text_x,
            y,
            font=self.small_font,
            color=(0, 255, 0)
        )

        y += gap

        # États des doigts.
        if finger_state is not None:
            thumb_text = (
                "Pouce : deploye"
                if finger_state.thumb_extended
                else "Pouce : replie"
            )

            index_text = (
                "Index : deploye"
                if finger_state.index_extended
                else "Index : replie"
            )

            pinky_text = (
                "Petit doigt : deploye"
                if finger_state.pinky_extended
                else "Petit doigt : replie"
            )
        else:
            thumb_text = "Pouce : indisponible"
            index_text = "Index : indisponible"
            pinky_text = "Petit doigt : indisponible"

        self._draw_text(screen, thumb_text, text_x, y)
        y += gap

        self._draw_text(screen, index_text, text_x, y)
        y += gap

        self._draw_text(screen, pinky_text, text_x, y)

    def draw(self, screen, panel_rect, hand_controller):
        """
        Dessine le panneau webcam complet.

        Paramètres :
            screen :
                surface principale Pygame.

            panel_rect :
                zone à droite réservée à la webcam.

            hand_controller :
                contrôleur main contenant la dernière image webcam,
                les landmarks et l'état des doigts.
        """

        # Fond général du panneau droit.
        pygame.draw.rect(
            screen,
            (18, 18, 22),
            panel_rect
        )

        # Ligne de séparation entre jeu et caméra.
        pygame.draw.line(
            screen,
            (70, 70, 75),
            (panel_rect.x, panel_rect.y),
            (panel_rect.x, panel_rect.bottom),
            2
        )

        # Titre du panneau.
        self._draw_text(
            screen,
            "Camera MediaPipe",
            panel_rect.x + 15,
            panel_rect.y + 15,
            font=self.font,
            color=settings.WHITE
        )

        # Cas où la webcam ou MediaPipe est indisponible.
        if hand_controller is None:
            self._draw_text(
                screen,
                "Webcam indisponible",
                panel_rect.x + 15,
                panel_rect.y + 55,
                color=(255, 90, 90)
            )
            return

        frame_bgr = hand_controller.last_frame_bgr
        hand_landmarks = hand_controller.last_hand_landmarks
        finger_state = hand_controller.last_finger_state
        command = hand_controller.last_command

        if frame_bgr is None:
            self._draw_text(
                screen,
                "Aucune image camera",
                panel_rect.x + 15,
                panel_rect.y + 55,
                color=(255, 90, 90)
            )
            return

        # Copie de l'image pour éviter de modifier l'originale.
        frame_to_draw = frame_bgr.copy()

        # Dessin des landmarks directement sur l'image OpenCV.
        if hand_landmarks is not None:
            self.mp_draw.draw_landmarks(
                frame_to_draw,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS
            )

        # Conversion BGR OpenCV vers RGB.
        frame_rgb = cv2.cvtColor(frame_to_draw, cv2.COLOR_BGR2RGB)

        frame_height, frame_width, _ = frame_rgb.shape

        # Conversion NumPy -> surface Pygame.
        # Pygame attend les dimensions dans l'ordre largeur/hauteur.
        camera_surface = pygame.surfarray.make_surface(
            frame_rgb.swapaxes(0, 1)
        )

        # Zone disponible pour l'image webcam.
        image_area = pygame.Rect(
            panel_rect.x,
            panel_rect.y + 45,
            panel_rect.width,
            panel_rect.height - 65
        )

        # Calcul d'un rectangle sans déformer l'image webcam.
        image_rect = self._fit_rect(
            source_width=frame_width,
            source_height=frame_height,
            target_rect=image_area,
            margin=12
        )

        # Redimensionnement de la webcam.
        camera_surface = pygame.transform.smoothscale(
            camera_surface,
            (image_rect.width, image_rect.height)
        )

        # Affichage de la webcam.
        screen.blit(camera_surface, image_rect)

        # Bordure autour de la webcam.
        pygame.draw.rect(
            screen,
            (90, 90, 95),
            image_rect,
            2
        )

        # Petit panneau noir avec les informations de commande.
        self._draw_command_overlay(
            screen=screen,
            image_rect=image_rect,
            finger_state=finger_state,
            command=command
        )