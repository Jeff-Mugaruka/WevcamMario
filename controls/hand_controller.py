"""
controls/hand_controller.py

Ce module transforme la reconnaissance des doigts en commandes de jeu.

Il orchestre :
- la webcam ;
- le détecteur de main MediaPipe ;
- l'analyseur de doigts ;
- la vue de debug ;
- la conversion vers l'objet Command.

Responsabilité :
    doigts détectés → Command(left, right, jump)
"""

import time

from config import settings

from controls.command import Command

from camera.webcam import Webcam
from vision.hand_detector import HandDetector
from vision.finger_analyzer import FingerAnalyzer, FingerState
from vision.finger_debug_view import FingerDebugView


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
        show_debug=settings.SHOW_DEBUG_CAMERA
    ):
        """
        Initialise toute la chaîne de contrôle par la main.

        Paramètres :
            camera_index :
                index de la webcam.

            show_debug :
                True pour afficher la fenêtre caméra de debug.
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

        # Vue de debug OpenCV.
        self.debug_view = FingerDebugView() if show_debug else None

        # Dernier état connu des doigts.
        self.last_finger_state = FingerState()

        # Dernière commande produite.
        self.last_command = Command(source="HAND", label="NEUTRE")

        # État précédent du pouce.
        # Sert à déclencher le saut seulement au moment où le pouce vient d'être levé.
        self.previous_thumb_state = False

        # Dernier instant où un saut a été déclenché.
        self.last_jump_time = 0

    def _compute_jump_from_thumb(self, thumb_extended):
        """
        Transforme l'état du pouce en impulsion de saut.

        Pourquoi ne pas simplement faire :
            jump = thumb_extended

        Parce que si le pouce reste levé pendant 1 seconde,
        le joueur pourrait recevoir 60 demandes de saut à 60 FPS.

        On veut plutôt détecter le passage :
            pouce replié → pouce déployé

        C'est ce qu'on appelle un front montant.
        """

        now = time.time()

        jump = False

        # Le saut est déclenché uniquement si le pouce vient d'être levé.
        thumb_just_raised = thumb_extended and not self.previous_thumb_state

        if thumb_just_raised:
            # Le cooldown évite les sauts parasites.
            if now - self.last_jump_time >= settings.JUMP_COOLDOWN:
                jump = True
                self.last_jump_time = now

        # Mémorisation de l'état actuel pour la prochaine frame.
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
                commande de jeu abstraite.
        """

        command = Command(source="HAND")

        # ----------------------------------------------------
        # Déplacement horizontal
        # ----------------------------------------------------
        # Index seul : droite.
        # Petit doigt seul : gauche.
        # Index + petit doigt : conflit, donc aucun déplacement.
        if finger_state.index_extended and not finger_state.pinky_extended:
            command.right = True

        elif finger_state.pinky_extended and not finger_state.index_extended:
            command.left = True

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
            self.last_finger_state = FingerState(label="ERREUR_CAMERA")
            self.last_command = Command(source="HAND", label="NEUTRE")
            return self.last_command

        # Détection de la main.
        hand_landmarks, _ = self.hand_detector.detect(frame)

        # Analyse des doigts.
        finger_state = self.finger_analyzer.analyze(hand_landmarks)

        # Si aucune main n'est détectée, il faut aussi réinitialiser
        # l'état précédent du pouce pour éviter un faux saut au retour.
        if hand_landmarks is None:
            self.previous_thumb_state = False

        # Conversion doigts → commande.
        command = self._map_fingers_to_command(finger_state)

        # Sauvegarde pour le HUD ou le debug.
        self.last_finger_state = finger_state
        self.last_command = command

        # Affichage de la fenêtre de debug si activée.
        if self.debug_view is not None:
            self.debug_view.draw(
                frame_bgr=frame,
                hand_landmarks=hand_landmarks,
                finger_state=finger_state,
                command=command
            )

        return command

    def release(self):
        """
        Libère proprement toutes les ressources utilisées par le contrôle main.
        """

        if self.webcam is not None:
            self.webcam.release()

        if self.hand_detector is not None:
            self.hand_detector.close()

        if self.debug_view is not None:
            self.debug_view.close()