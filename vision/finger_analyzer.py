"""
vision/finger_analyzer.py

Ce module analyse les landmarks de la main pour déterminer
si certains doigts sont déployés ou repliés.

Dans ce projet, seuls trois doigts nous intéressent :

- pouce       : saut
- index       : déplacement à droite
- petit doigt : déplacement à gauche

Responsabilité unique :
- recevoir des landmarks MediaPipe ;
- analyser la géométrie de la main ;
- retourner l'état des doigts.

Ce module ne doit pas créer directement une commande de jeu.
La transformation des doigts en commande appartient à controls/hand_controller.py.
"""

import math

from dataclasses import dataclass
from collections import deque

from config import settings


@dataclass
class FingerState:
    """
    Représente l'état des doigts utiles au contrôle du jeu.

    thumb_extended :
        True si le pouce est considéré comme déployé.

    index_extended :
        True si l'index est considéré comme déployé.

    pinky_extended :
        True si le petit doigt est considéré comme déployé.

    fist_closed :
        True si aucun des trois doigts utiles n'est déployé.

    label :
        texte lisible pour le debug et le HUD.
    """

    thumb_extended: bool = False
    index_extended: bool = False
    pinky_extended: bool = False
    fist_closed: bool = True
    label: str = "POING_FERME"


class FingerAnalyzer:
    """
    Analyseur de doigts basé sur les landmarks MediaPipe.

    MediaPipe fournit seulement des coordonnées.
    Il ne dit pas directement :
        "le pouce est levé"
        "l'index est déployé"

    Cette classe ajoute donc une logique géométrique au-dessus de MediaPipe.
    """

    def __init__(
        self,
        stabilization_frames=settings.FINGER_STABILIZATION_FRAMES,
        min_true_frames=settings.FINGER_MIN_TRUE_FRAMES
    ):
        """
        Initialise l'analyseur.

        stabilization_frames :
            nombre de frames conservées pour stabiliser la détection.

        min_true_frames :
            nombre minimal de détections positives nécessaires
            pour considérer un doigt comme réellement déployé.
        """

        self.stabilization_frames = stabilization_frames
        self.min_true_frames = min_true_frames

        # Buffers de stabilisation.
        # Ils réduisent les changements brusques dus aux erreurs ponctuelles.
        self.thumb_buffer = deque(maxlen=self.stabilization_frames)
        self.index_buffer = deque(maxlen=self.stabilization_frames)
        self.pinky_buffer = deque(maxlen=self.stabilization_frames)

    # ========================================================
    # MÉTHODES UTILITAIRES
    # ========================================================

    def _point(self, landmarks, landmark_id):
        """
        Retourne un landmark sous forme de tuple.

        Les coordonnées MediaPipe sont normalisées :
        - x est compris entre 0 et 1 ;
        - y est compris entre 0 et 1 ;
        - z représente une profondeur relative approximative.
        """

        point = landmarks[landmark_id]

        return point.x, point.y, point.z

    def _distance_2d(self, point_a, point_b):
        """
        Calcule la distance 2D entre deux points.

        On utilise seulement x et y.
        Le z de MediaPipe est moins stable selon les webcams.
        """

        return math.sqrt(
            (point_a[0] - point_b[0]) ** 2
            + (point_a[1] - point_b[1]) ** 2
        )

    def _angle(self, point_a, point_b, point_c):
        """
        Calcule l'angle ABC en degrés.

        point_b est le sommet de l'angle.

        Exemple :
            angle(MCP, PIP, DIP)

        Un doigt déployé produit généralement un angle plus grand.
        Un doigt plié produit un angle plus petit.
        """

        vector_ba = (
            point_a[0] - point_b[0],
            point_a[1] - point_b[1]
        )

        vector_bc = (
            point_c[0] - point_b[0],
            point_c[1] - point_b[1]
        )

        dot_product = (
            vector_ba[0] * vector_bc[0]
            + vector_ba[1] * vector_bc[1]
        )

        norm_ba = math.sqrt(vector_ba[0] ** 2 + vector_ba[1] ** 2)
        norm_bc = math.sqrt(vector_bc[0] ** 2 + vector_bc[1] ** 2)

        if norm_ba == 0 or norm_bc == 0:
            return 0

        cosine = dot_product / (norm_ba * norm_bc)

        # Sécurité numérique pour éviter les erreurs acos.
        cosine = max(-1, min(1, cosine))

        return math.degrees(math.acos(cosine))

    def _stable_value(self, buffer, raw_value):
        """
        Stabilise une détection booléenne sur plusieurs frames.

        Exemple :
        Si l'index est détecté comme déployé sur au moins 3 des 5 dernières
        frames, alors on considère qu'il est réellement déployé.
        """

        buffer.append(bool(raw_value))

        return sum(buffer) >= self.min_true_frames

    def reset(self):
        """
        Réinitialise les buffers de stabilisation.

        Cette méthode est utile lorsque la main disparaît de la caméra.
        """

        self.thumb_buffer.clear()
        self.index_buffer.clear()
        self.pinky_buffer.clear()

    # ========================================================
    # DÉTECTION DES DOIGTS LONGS : INDEX ET PETIT DOIGT
    # ========================================================

    def _is_long_finger_extended(
        self,
        landmarks,
        mcp_id,
        pip_id,
        dip_id,
        tip_id
    ):
        """
        Détermine si un doigt long est déployé.

        Cette méthode est utilisée pour :
        - l'index ;
        - le petit doigt.

        Les doigts longs ont quatre points principaux :
        - MCP : base du doigt ;
        - PIP : première articulation ;
        - DIP : deuxième articulation ;
        - TIP : bout du doigt.

        Critères utilisés :
        1. Le doigt doit être relativement droit.
        2. Le bout du doigt doit être plus loin du poignet que l'articulation PIP.
        """

        wrist = self._point(landmarks, 0)

        mcp = self._point(landmarks, mcp_id)
        pip = self._point(landmarks, pip_id)
        dip = self._point(landmarks, dip_id)
        tip = self._point(landmarks, tip_id)

        # Angle au niveau de PIP.
        pip_angle = self._angle(mcp, pip, dip)

        # Angle au niveau de DIP.
        dip_angle = self._angle(pip, dip, tip)

        # Distance du bout du doigt par rapport au poignet.
        tip_distance = self._distance_2d(wrist, tip)

        # Distance de l'articulation PIP par rapport au poignet.
        pip_distance = self._distance_2d(wrist, pip)

        # Un doigt tendu a généralement des angles élevés.
        angle_ok = pip_angle > 145 and dip_angle > 145

        # Le bout du doigt doit être nettement plus loin que PIP.
        distance_ok = tip_distance > pip_distance + 0.020

        return angle_ok and distance_ok

    # ========================================================
    # DÉTECTION DU POUCE
    # ========================================================

    def _is_thumb_extended(self, landmarks):
        """
        Détermine si le pouce est déployé.

        Le pouce est plus difficile à détecter que l'index, car :
        - il n'est pas orienté comme les autres doigts ;
        - il peut se déplacer horizontalement ou verticalement ;
        - il peut être partiellement caché par la paume.

        Dans les images de référence du projet, le pouce de commande
        correspond surtout à un pouce clairement levé ou sorti du poing.
        """

        wrist = self._point(landmarks, 0)

        thumb_cmc = self._point(landmarks, 1)
        thumb_mcp = self._point(landmarks, 2)
        thumb_ip = self._point(landmarks, 3)
        thumb_tip = self._point(landmarks, 4)

        index_mcp = self._point(landmarks, 5)

        # Angles du pouce.
        mcp_angle = self._angle(thumb_cmc, thumb_mcp, thumb_ip)
        ip_angle = self._angle(thumb_mcp, thumb_ip, thumb_tip)

        # Distance du bout du pouce par rapport au poignet.
        tip_distance = self._distance_2d(wrist, thumb_tip)

        # Distance de la base du pouce par rapport au poignet.
        mcp_distance = self._distance_2d(wrist, thumb_mcp)

        # Distance entre le bout du pouce et la base de l'index.
        # Si le pouce est replié sur la paume, cette distance est souvent faible.
        thumb_index_distance = self._distance_2d(thumb_tip, index_mcp)

        # Dans le geste de saut prévu, le pouce est généralement orienté
        # vers le haut. En coordonnées image, plus y est petit, plus le point est haut.
        thumb_goes_up = thumb_tip[1] < thumb_ip[1] and thumb_tip[1] < thumb_mcp[1]

        # Le pouce doit être suffisamment ouvert.
        angle_ok = mcp_angle > 120 and ip_angle > 130

        # Le bout du pouce doit être assez éloigné du poignet.
        distance_ok = tip_distance > mcp_distance + 0.030

        # Le pouce doit être séparé de la zone centrale de la main.
        separation_ok = thumb_index_distance > 0.070

        return angle_ok and distance_ok and separation_ok and thumb_goes_up

    # ========================================================
    # ANALYSE PRINCIPALE
    # ========================================================

    def analyze(self, hand_landmarks):
        """
        Analyse les landmarks de la main.

        Paramètre :
            hand_landmarks :
                objet MediaPipe contenant les 21 landmarks de la main.

        Retour :
            FingerState :
                état stabilisé du pouce, de l'index et du petit doigt.
        """

        if hand_landmarks is None:
            self.reset()
            return FingerState(label="AUCUNE_MAIN")

        landmarks = hand_landmarks.landmark

        # Détections brutes.
        raw_thumb = self._is_thumb_extended(landmarks)

        # Index :
        # 5 = MCP, 6 = PIP, 7 = DIP, 8 = TIP.
        raw_index = self._is_long_finger_extended(
            landmarks,
            mcp_id=5,
            pip_id=6,
            dip_id=7,
            tip_id=8
        )

        # Petit doigt :
        # 17 = MCP, 18 = PIP, 19 = DIP, 20 = TIP.
        raw_pinky = self._is_long_finger_extended(
            landmarks,
            mcp_id=17,
            pip_id=18,
            dip_id=19,
            tip_id=20
        )

        # Stabilisation des résultats.
        thumb = self._stable_value(self.thumb_buffer, raw_thumb)
        index = self._stable_value(self.index_buffer, raw_index)
        pinky = self._stable_value(self.pinky_buffer, raw_pinky)

        fist_closed = not thumb and not index and not pinky

        # Libellé lisible.
        labels = []

        if thumb:
            labels.append("POUCE")

        if index:
            labels.append("INDEX")

        if pinky:
            labels.append("PETIT_DOIGT")

        if not labels:
            labels.append("POING_FERME")

        return FingerState(
            thumb_extended=thumb,
            index_extended=index,
            pinky_extended=pinky,
            fist_closed=fist_closed,
            label=" + ".join(labels)
        )