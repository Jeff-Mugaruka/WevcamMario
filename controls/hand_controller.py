"""
controls/hand_controller.py

Ce module transforme la reconnaissance des doigts en commandes de jeu.

Il orchestre :
- la webcam ;
- le détecteur de main MediaPipe ;
- l'analyseur de doigts ;
- la conversion vers l'objet Command.

Nouvelle logique :
La fenêtre OpenCV séparée n'est plus utilisée.
La dernière image webcam est conservée pour être affichée directement
dans la fenêtre principale Pygame.
"""

import time

from config import settings

from controls.command import Command

from camera.webcam import Webcam
from vision.hand_detector import HandDetector
from vision.finger_analyzer import FingerAnalyzer, FingerState


class HandController:
    """
    Contrôleur de jeu basé sur les doigts.

    Règles du projet :
        - pouce déployé        : saut ;
        - index déployé        : déplacement à droite ;
        - petit doigt déployé  : déplacement à gauche ;
        - poing fermé          : aucune action.
    """

    def __init__(
        self,
        camera_index=settings.CAMERA_INDEX,
        show_debug=False
    ):
        """
        Initialise toute la chaîne de contrôle par la main.

        Paramètres :
            camera_index :
                index de la webcam.

            show_debug :
                conservé pour compatibilité.
                Dans cette version, la fenêtre OpenCV séparée n'est plus utilisée.
        """

        # Capture webcam.
        self.webcam = Webcam(
            camera_index=camera_index,
            mirror=settings.CAMERA_MIRROR
        )

        # Détection de la main avec MediaPipe.
        self.hand_detector = HandDetector()

        # Analyse géométrique des doigts.
        self.finger_analyzer = FingerAnalyzer()

        # Dernier état connu des doigts.
        self.last_finger_state = FingerState()

        # Dernière commande produite.
        self.last_command = Command(source="HAND", label="NEUTRE")

        # Dernière image webcam lue.
        # Elle sera affichée dans le panneau droit de la fenêtre Pygame.
        self.last_frame_bgr = None

        # Derniers landmarks détectés.
        # Ils seront utilisés pour dessiner les points MediaPipe
        # directement dans le panneau webcam intégré.
        self.last_hand_landmarks = None

        # État précédent du pouce.
        # Sert à déclencher le saut uniquement lorsque le pouce vient d'être levé.
        self.previous_thumb_state = False

        # Dernier instant où un saut a été déclenché.
        self.last_jump_time = 0

    def _compute_jump_from_thumb(self, thumb_extended):
        """
        Transforme l'état du pouce en impulsion de saut.

        Le saut est déclenché uniquement au passage :
            pouce replié -> pouce déployé

        Cela évite que le joueur saute plusieurs fois si le pouce reste levé.
        """

        now = time.time()

        jump = False

        thumb_just_raised = thumb_extended and not self.previous_thumb_state

        if thumb_just_raised:
            if now - self.last_jump_time >= settings.JUMP_COOLDOWN:
                jump = True
                self.last_jump_time = now

        self.previous_thumb_state = thumb_extended

        return jump

    def _map_fingers_to_command(self, finger_state):
        """
        Convertit l'état des doigts en commande de jeu.

        Paramètre :
            finger_state :
                état stabilisé des doigts.

        Retour :
            Command :
                commande abstraite utilisée par le jeu.
        """

        command = Command(source="HAND")

        # ----------------------------------------------------
        # Déplacement horizontal
        # ----------------------------------------------------
        # Index seul : aller à droite.
        if finger_state.index_extended and not finger_state.pinky_extended:
            command.right = True

        # Petit doigt seul : aller à gauche.
        elif finger_state.pinky_extended and not finger_state.index_extended:
            command.left = True

        # Index + petit doigt :
        # conflit gauche/droite, donc aucun déplacement horizontal.
        else:
            command.left = False
            command.right = False

        # ----------------------------------------------------
        # Saut
        # ----------------------------------------------------
        command.jump = self._compute_jump_from_thumb(
            finger_state.thumb_extended
        )

        command.normalize()
        command.update_label()

        return command

    def get_command(self):
        """
        Lit la webcam, détecte la main, analyse les doigts
        puis retourne une commande de jeu.

        Retour :
            Command :
                commande issue de la main.
        """

        # Lecture de la webcam.
        success, frame = self.webcam.read_frame()

        if not success:
            self.last_frame_bgr = None
            self.last_hand_landmarks = None
            self.last_finger_state = FingerState(label="ERREUR_CAMERA")
            self.last_command = Command(source="HAND", label="NEUTRE")
            return self.last_command

        # On garde l'image courante pour l'affichage dans Pygame.
        self.last_frame_bgr = frame.copy()

        # Détection de la main.
        hand_landmarks, _ = self.hand_detector.detect(frame)

        # Sauvegarde des landmarks pour le panneau webcam.
        self.last_hand_landmarks = hand_landmarks

        # Analyse des doigts.
        finger_state = self.finger_analyzer.analyze(hand_landmarks)

        # Si aucune main n'est détectée, on réinitialise l'état du pouce.
        # Cela évite un faux saut lorsque la main revient dans le champ.
        if hand_landmarks is None:
            self.previous_thumb_state = False

        # Conversion doigts -> commande.
        command = self._map_fingers_to_command(finger_state)

        # Sauvegarde pour le HUD et le panneau webcam.
        self.last_finger_state = finger_state
        self.last_command = command

        return command

    def release(self):
        """
        Libère proprement toutes les ressources utilisées par le contrôle main.
        """

        if self.webcam is not None:
            self.webcam.release()
            self.webcam = None

        if self.hand_detector is not None:
            self.hand_detector.close()
            self.hand_detector = None