"""
vision/hand_detector.py

Ce module est responsable de la détection de la main avec MediaPipe.

Responsabilité unique :
- recevoir une image OpenCV ;
- la convertir au format attendu par MediaPipe ;
- détecter la main ;
- retourner les landmarks de la main.

Ce module ne doit pas interpréter les gestes.
Ce module ne doit pas savoir que le projet contrôle un joueur.
"""

import cv2
import mediapipe as mp

from config import settings


class HandDetector:
    """
    Détecteur de main basé sur MediaPipe Hands.
    """

    def __init__(
        self,
        max_num_hands=settings.MAX_NUM_HANDS,
        detection_confidence=settings.HAND_DETECTION_CONFIDENCE,
        tracking_confidence=settings.HAND_TRACKING_CONFIDENCE
    ):
        """
        Initialise MediaPipe Hands.

        Paramètres :
            max_num_hands :
                nombre maximal de mains à détecter.

            detection_confidence :
                seuil minimal de confiance pour la détection initiale.

            tracking_confidence :
                seuil minimal de confiance pour le suivi de la main.
        """

        self.mp_hands = mp.solutions.hands

        # Objet principal MediaPipe utilisé pour détecter les mains.
        self.hands = self.mp_hands.Hands(
            max_num_hands=max_num_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )

    def detect(self, frame_bgr):
        """
        Détecte une main dans une image OpenCV.

        Paramètre :
            frame_bgr :
                image OpenCV au format BGR.

        Retour :
            tuple(hand_landmarks, result)

            - hand_landmarks :
                landmarks de la première main détectée.
                None si aucune main n'est détectée.

            - result :
                résultat complet retourné par MediaPipe.
                Utile pour le debug éventuel.
        """

        if frame_bgr is None:
            return None, None

        # MediaPipe attend une image RGB, alors qu'OpenCV fournit du BGR.
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

        # Traitement de l'image par MediaPipe.
        result = self.hands.process(frame_rgb)

        # Si aucune main n'est détectée, on retourne None.
        if not result.multi_hand_landmarks:
            return None, result

        # Dans ce projet, on utilise uniquement la première main détectée.
        hand_landmarks = result.multi_hand_landmarks[0]

        return hand_landmarks, result

    def close(self):
        """
        Ferme proprement l'objet MediaPipe Hands.
        """

        if self.hands is not None:
            self.hands.close()
            self.hands = None