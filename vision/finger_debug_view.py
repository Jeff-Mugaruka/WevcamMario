"""
vision/finger_debug_view.py

Ce module affiche une fenêtre OpenCV de debug.

Responsabilité :
- afficher l'image de la webcam ;
- dessiner les landmarks MediaPipe ;
- afficher l'état des doigts ;
- afficher la commande produite.

Ce module ne contrôle pas le jeu.
Il sert uniquement à observer ce que MediaPipe détecte.
"""

import cv2
import mediapipe as mp


class FingerDebugView:
    """
    Vue de debug pour la reconnaissance des doigts.
    """

    def __init__(self, window_name="MaroMediaPipe - Debug doigts"):
        """
        Initialise la fenêtre de debug.

        window_name :
            nom de la fenêtre OpenCV.
        """

        self.window_name = window_name

        # MediaPipe fournit aussi des outils de dessin.
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils

        # Indique si l'affichage est actif.
        self.visible = True

    def draw(self, frame_bgr, hand_landmarks, finger_state, command):
        """
        Dessine les informations de debug.

        Paramètres :
            frame_bgr :
                image OpenCV au format BGR.

            hand_landmarks :
                landmarks MediaPipe de la main.

            finger_state :
                état des doigts retourné par FingerAnalyzer.

            command :
                commande retournée par HandController.
        """

        if frame_bgr is None or not self.visible:
            return

        height, width, _ = frame_bgr.shape

        # ----------------------------------------------------
        # DESSIN DES LANDMARKS MEDIAPIPE
        # ----------------------------------------------------

        if hand_landmarks is not None:
            self.mp_draw.draw_landmarks(
                frame_bgr,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS
            )

        # ----------------------------------------------------
        # PANNEAU NOIR REDUIT EN HAUT A DROITE
        # ----------------------------------------------------

        panel_width = 360
        panel_height = 130
        margin = 15

        panel_x1 = width - panel_width - margin
        panel_y1 = margin
        panel_x2 = width - margin
        panel_y2 = panel_y1 + panel_height

        # Fond noir du panneau.
        cv2.rectangle(
            frame_bgr,
            (panel_x1, panel_y1),
            (panel_x2, panel_y2),
            (0, 0, 0),
            -1
        )

        # Bordure discrète du panneau.
        cv2.rectangle(
            frame_bgr,
            (panel_x1, panel_y1),
            (panel_x2, panel_y2),
            (80, 80, 80),
            1
        )

        # ----------------------------------------------------
        # TEXTES DU PANNEAU
        # ----------------------------------------------------

        text_x = panel_x1 + 15
        y = panel_y1 + 28
        line_gap = 25

        # Commande détectée.
        cv2.putText(
            frame_bgr,
            f"Commande : {command.label}",
            (text_x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.58,
            (0, 255, 0),
            2
        )

        y += line_gap

        # Etat du pouce.
        thumb_text = "Pouce : deploye" if finger_state.thumb_extended else "Pouce : replie"

        cv2.putText(
            frame_bgr,
            thumb_text,
            (text_x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        y += line_gap

        # Etat de l'index.
        index_text = "Index : deploye" if finger_state.index_extended else "Index : replie"

        cv2.putText(
            frame_bgr,
            index_text,
            (text_x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        y += line_gap

        # Etat du petit doigt.
        pinky_text = "Petit doigt : deploye" if finger_state.pinky_extended else "Petit doigt : replie"

        cv2.putText(
            frame_bgr,
            pinky_text,
            (text_x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        # ----------------------------------------------------
        # AIDE EN BAS DE LA FENETRE
        # ----------------------------------------------------

        cv2.putText(
            frame_bgr,
            "Pouce=saut | Index=droite | Petit doigt=gauche | Poing=neutre",
            (25, height - 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2
        )

        # Affichage de la fenêtre.
        cv2.imshow(self.window_name, frame_bgr)

        # Nécessaire pour rafraîchir correctement la fenêtre OpenCV.
        cv2.waitKey(1)

    def close(self):
        """
        Ferme proprement les fenêtres OpenCV.
        """

        cv2.destroyAllWindows()