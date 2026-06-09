"""
config/settings.py

Ce module contient toutes les constantes globales du projet webcamMario.

Objectif :
- centraliser les paramètres importants ;
- éviter les valeurs écrites directement dans les autres modules ;
- faciliter la maintenance du projet.
"""


# ============================================================
# CONFIGURATION DE LA FENÊTRE PRINCIPALE
# ============================================================

WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 700

MIN_WINDOW_WIDTH = 900
MIN_WINDOW_HEIGHT = 520

CAMERA_PANEL_RATIO = 0.32

CAMERA_PANEL_MIN_WIDTH = 320
CAMERA_PANEL_MAX_WIDTH = 520


# ============================================================
# CONFIGURATION DE LA SURFACE LOGIQUE DU JEU
# ============================================================

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600

FPS = 60


# ============================================================
# CONFIGURATION DU CHRONOMÈTRE
# ============================================================

# Durée totale du niveau en secondes.
# 5 minutes = 300 secondes.
GAME_DURATION_SECONDS = 5 * 60


# ============================================================
# CONFIGURATION DU MONDE DU JEU
# ============================================================

LEVEL_WIDTH = 3400


# ============================================================
# CONFIGURATION DU JOUEUR
# ============================================================

PLAYER_WIDTH = 42
PLAYER_HEIGHT = 54

PLAYER_START_X = 80
PLAYER_START_Y = 440

PLAYER_SPEED = 6

# Valeur négative car l'axe Y augmente vers le bas dans Pygame.
PLAYER_JUMP_FORCE = -16

GRAVITY = 0.8
MAX_FALL_SPEED = 18

PLAYER_INITIAL_LIVES = 3


# ============================================================
# CONFIGURATION WEBCAM / MEDIAPIPE
# ============================================================

CAMERA_INDEX = 0

CAMERA_MIRROR = True

# La caméra est intégrée dans la fenêtre principale Pygame.
SHOW_DEBUG_CAMERA = False

MAX_NUM_HANDS = 1

HAND_DETECTION_CONFIDENCE = 0.70
HAND_TRACKING_CONFIDENCE = 0.70


# ============================================================
# CONFIGURATION DE LA RECONNAISSANCE DES DOIGTS
# ============================================================

FINGER_STABILIZATION_FRAMES = 5
FINGER_MIN_TRUE_FRAMES = 3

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