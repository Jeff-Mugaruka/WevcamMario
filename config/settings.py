"""
config/settings.py

Ce fichier contient toutes les constantes globales du projet WebcamMario.

Objectif :
- centraliser les paramètres importants ;
- éviter les valeurs écrites directement dans les autres modules ;
- faciliter la maintenance du projet.
"""


# ============================================================
# CONFIGURATION DE LA FENÊTRE PYGAME
# ============================================================

# Largeur de la fenêtre du jeu en pixels.
SCREEN_WIDTH = 1000

# Hauteur de la fenêtre du jeu en pixels.
SCREEN_HEIGHT = 600

# Nombre d'images par seconde.
FPS = 60


# ============================================================
# CONFIGURATION DU MONDE
# ============================================================

# Largeur totale du niveau.
# Le niveau est plus large que la fenêtre pour permettre le scrolling.
LEVEL_WIDTH = 3400


# ============================================================
# CONFIGURATION DU JOUEUR
# ============================================================

# Largeur du joueur.
PLAYER_WIDTH = 42

# Hauteur du joueur.
PLAYER_HEIGHT = 54

# Position initiale du joueur.
PLAYER_START_X = 80
PLAYER_START_Y = 440

# Vitesse horizontale du joueur.
PLAYER_SPEED = 6

# Force du saut.
# Valeur négative car l'axe Y de Pygame augmente vers le bas.
PLAYER_JUMP_FORCE = -16

# Gravité appliquée au joueur à chaque frame.
GRAVITY = 0.8

# Vitesse maximale de chute.
MAX_FALL_SPEED = 18

# Nombre de vies initial.
PLAYER_INITIAL_LIVES = 3


# ============================================================
# CONFIGURATION WEBCAM / MEDIAPIPE
# ============================================================

# Index de la webcam principale.
CAMERA_INDEX = 0

# Effet miroir pour rendre le contrôle plus naturel.
CAMERA_MIRROR = True

# Affichage de la fenêtre de debug caméra.
SHOW_DEBUG_CAMERA = True

# Nombre maximum de mains à détecter.
MAX_NUM_HANDS = 1

# Seuil de confiance pour la détection de la main.
HAND_DETECTION_CONFIDENCE = 0.70

# Seuil de confiance pour le suivi de la main.
HAND_TRACKING_CONFIDENCE = 0.70


# ============================================================
# CONFIGURATION DES DOIGTS
# ============================================================

# Nombre de frames utilisées pour stabiliser la détection.
FINGER_STABILIZATION_FRAMES = 5

# Nombre minimal de détections positives parmi les dernières frames.
FINGER_MIN_TRUE_FRAMES = 3

# Délai minimal entre deux sauts déclenchés par le pouce.
JUMP_COOLDOWN = 0.35


# ============================================================
# COULEURS
# ============================================================

WHITE = (255, 255, 255)
BLACK = (20, 20, 25)

SKY = (92, 178, 255)

GREEN = (60, 180, 80)
DARK_GREEN = (30, 120, 55)

BROWN = (120, 76, 45)

YELLOW = (255, 215, 0)
RED = (220, 50, 50)
BLUE = (40, 90, 220)
ORANGE = (255, 140, 40)
PURPLE = (120, 70, 200)
GRAY = (90, 90, 100)