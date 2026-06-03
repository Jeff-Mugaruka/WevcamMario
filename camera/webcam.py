"""
camera/webcam.py

Ce module gère uniquement la webcam.

Responsabilité unique :
- ouvrir la caméra ;
- lire une image ;
- appliquer éventuellement l'effet miroir ;
- libérer proprement la caméra.

Ce module ne doit pas analyser les doigts.
Ce module ne doit pas connaître Pygame.
Ce module ne doit pas connaître le joueur.

Il fournit simplement des images aux modules de vision.
"""

import cv2

from config import settings


class Webcam:
    """
    Classe responsable de la capture vidéo.

    Elle encapsule cv2.VideoCapture afin que le reste du projet
    ne dépende pas directement d'OpenCV pour accéder à la webcam.
    """

    def __init__(
        self,
        camera_index=settings.CAMERA_INDEX,
        mirror=settings.CAMERA_MIRROR
    ):
        """
        Initialise la webcam.

        Paramètres :
            camera_index :
                index de la caméra à utiliser.
                0 correspond généralement à la webcam principale.

            mirror :
                si True, l'image est inversée horizontalement.
                Cela donne un effet miroir plus naturel pour l'utilisateur.
        """

        self.camera_index = camera_index
        self.mirror = mirror

        # Création de l'objet de capture OpenCV.
        self.cap = cv2.VideoCapture(self.camera_index)

        # Vérification de l'ouverture correcte de la caméra.
        if not self.cap.isOpened():
            raise RuntimeError(
                f"Impossible d'ouvrir la webcam avec l'index {self.camera_index}."
            )

    def read_frame(self):
        """
        Lit une image depuis la webcam.

        Retour :
            tuple(bool, frame)

            - bool :
                True si l'image a été lue correctement.
                False sinon.

            - frame :
                image OpenCV au format BGR.
                None si la lecture échoue.
        """

        success, frame = self.cap.read()

        if not success:
            return False, None

        # Effet miroir pour rendre le contrôle plus naturel.
        if self.mirror:
            frame = cv2.flip(frame, 1)

        return True, frame

    def release(self):
        """
        Libère proprement la webcam.

        Cette méthode doit être appelée à la fermeture du jeu.
        """

        if self.cap is not None:
            self.cap.release()
            self.cap = None