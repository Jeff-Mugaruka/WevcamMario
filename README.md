# webcamMario

## 1. Présentation générale

**webcamMario** est un prototype de jeu de plateforme 2D développé en **Python**.  
Le jeu reprend les mécaniques générales d’un jeu de plateforme classique : déplacement horizontal, saut, gravité, plateformes, ennemis, pièces à collecter, score, vies et fin de niveau.

La particularité du projet est que le personnage peut être contrôlé à l’aide des doigts, via une webcam, grâce à **MediaPipe** et **OpenCV**.

Le projet combine donc deux domaines :

1. le développement de jeu 2D avec **Pygame** ;
2. l’interaction homme-machine par reconnaissance gestuelle avec **MediaPipe**.

---

## 2. Objectif du projet

L’objectif principal de **webcamMario** est de démontrer qu’il est possible de contrôler un personnage de jeu vidéo sans clavier principal, en utilisant uniquement des gestes simples de la main.

Le système détecte trois doigts :

| Doigt détecté | Action associée |
|--------------|----------------|
| Pouce déployé | Sauter |
| Index déployé | Aller à droite |
| Petit doigt déployé | Aller à gauche |
| Poing fermé | Ne pas bouger |

Un contrôle clavier reste disponible comme solution de secours, afin que le jeu puisse fonctionner même si la webcam ou MediaPipe ne sont pas disponibles.

---

## 3. Principe de fonctionnement

Le fonctionnement général du projet est le suivant :

```text
Webcam
  ↓
OpenCV
  ↓
MediaPipe Hands
  ↓
Détection des landmarks de la main
  ↓
Analyse du pouce, de l’index et du petit doigt
  ↓
Transformation des doigts en commandes
  ↓
Déplacement du joueur dans Pygame
```

MediaPipe ne comprend pas directement les gestes.  
Il fournit seulement les coordonnées des points de la main, appelés **landmarks**.

C’est donc le projet qui interprète ces coordonnées pour déterminer si :

- le pouce est déployé ;
- l’index est déployé ;
- le petit doigt est déployé ;
- la main est fermée.

---

## 4. Technologies utilisées

| Technologie | Version recommandée | Rôle |
|------------|---------------------|------|
| Python | 3.9.7 | Langage principal du projet |
| NumPy | 1.26.4 | Dépendance numérique utilisée par OpenCV et MediaPipe |
| OpenCV / opencv-python | 4.10.0.84 | Capture webcam et traitement d’image |
| MediaPipe | 0.10.14 | Détection de la main et extraction des landmarks |
| Pygame | 2.6.1 | Affichage du jeu 2D et gestion de la boucle graphique |

> Remarque : le choix de NumPy `1.26.4` est volontaire. Certaines versions récentes comme NumPy `2.x` peuvent provoquer des incompatibilités avec MediaPipe ou d’autres bibliothèques dans certains environnements Python.

---

## 5. Architecture du projet

Le projet respecte une séparation claire des responsabilités.  
Chaque dossier a un rôle précis.

```text
webcamMario/
│
├── main.py
├── requirements.txt
├── README.md
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── core/
│   ├── __init__.py
│   ├── game.py
│   └── game_state.py
│
├── controls/
│   ├── __init__.py
│   ├── command.py
│   ├── input_manager.py
│   ├── keyboard_controller.py
│   └── hand_controller.py
│
├── camera/
│   ├── __init__.py
│   └── webcam.py
│
├── vision/
│   ├── __init__.py
│   ├── hand_detector.py
│   ├── finger_analyzer.py
│   └── finger_debug_view.py
│
├── entities/
│   ├── __init__.py
│   ├── player.py
│   ├── enemy.py
│   ├── coin.py
│   └── level.py
│
├── physics/
│   ├── __init__.py
│   └── collision.py
│
└── render/
    ├── __init__.py
    ├── renderer.py
    └── hud.py
```

---

## 6. Description des modules

### 6.1. `main.py`

Point d’entrée principal du projet.

Ce fichier doit rester simple.  
Il crée une instance de la classe `Game` et lance la boucle principale.

```python
from core.game import Game

game = Game()
game.run()
```

---

### 6.2. `config/`

Ce dossier contient la configuration globale du projet.

Le fichier principal est :

```text
config/settings.py
```

Il contient notamment :

- largeur de la fenêtre ;
- hauteur de la fenêtre ;
- FPS ;
- vitesse du joueur ;
- gravité ;
- force du saut ;
- index de la webcam ;
- seuils MediaPipe ;
- couleurs utilisées dans le jeu.

L’objectif est d’éviter les valeurs fixes dispersées dans plusieurs fichiers.

---

### 6.3. `core/`

Ce dossier contient le cœur du jeu.

#### `core/game.py`

C’est l’orchestrateur principal.

Il est responsable de :

- l’initialisation de Pygame ;
- la création du joueur ;
- la création du niveau ;
- la lecture des commandes ;
- la mise à jour du jeu ;
- l’affichage ;
- la fermeture propre des ressources.

#### `core/game_state.py`

Définit les états possibles du jeu :

```text
RUNNING
PAUSED
GAME_OVER
VICTORY
QUIT
```

Cela permet d’éviter l’utilisation désordonnée de plusieurs variables booléennes.

---

### 6.4. `controls/`

Ce dossier gère toutes les commandes utilisateur.

Le joueur ne doit pas savoir si la commande vient :

- du clavier ;
- de la webcam ;
- de MediaPipe ;
- ou d’un autre périphérique futur.

Il reçoit uniquement une commande abstraite.

#### `controls/command.py`

Définit l’objet `Command`.

Exemple :

```python
Command(left=False, right=True, jump=True)
```

Cette commande signifie :

```text
Aller à droite et sauter.
```

#### `controls/keyboard_controller.py`

Transforme les touches du clavier en commandes.

#### `controls/hand_controller.py`

Transforme les doigts détectés en commandes de jeu.

Règles utilisées :

```text
Pouce déployé        → saut
Index déployé        → droite
Petit doigt déployé  → gauche
Poing fermé          → neutre
```

#### `controls/input_manager.py`

Fusionne les commandes issues de plusieurs sources.

Exemple :

```text
Clavier : saut
Main    : droite

Résultat : saut + droite
```

---

### 6.5. `camera/`

Ce dossier gère uniquement la webcam.

#### `camera/webcam.py`

Responsabilités :

- ouvrir la webcam ;
- lire une image ;
- appliquer l’effet miroir ;
- libérer la webcam à la fermeture.

Ce module ne doit pas analyser les gestes.  
Il fournit seulement des images.

---

### 6.6. `vision/`

Ce dossier contient la partie vision par ordinateur.

#### `vision/hand_detector.py`

Utilise MediaPipe pour détecter la main et retourner les landmarks.

#### `vision/finger_analyzer.py`

Analyse les landmarks pour déterminer l’état des doigts :

- pouce déployé ou replié ;
- index déployé ou replié ;
- petit doigt déployé ou replié ;
- poing fermé ou non.

C’est le module le plus sensible du projet, car la reconnaissance des gestes dépend fortement de la qualité de la détection.

#### `vision/finger_debug_view.py`

Affiche une fenêtre webcam de debug avec :

- l’image de la webcam ;
- les landmarks MediaPipe ;
- la commande détectée ;
- l’état du pouce ;
- l’état de l’index ;
- l’état du petit doigt.

---

### 6.7. `entities/`

Ce dossier contient les objets du jeu.

#### `entities/player.py`

Gère le personnage principal :

- position ;
- vitesse ;
- saut ;
- gravité ;
- score ;
- vies.

#### `entities/enemy.py`

Gère les ennemis :

- position ;
- déplacement automatique ;
- zone de patrouille.

#### `entities/coin.py`

Gère les pièces collectables.

#### `entities/level.py`

Gère le niveau :

- plateformes ;
- pièces ;
- ennemis ;
- drapeau de fin.

---

### 6.8. `physics/`

Ce dossier contient la logique physique et les collisions.

#### `physics/collision.py`

Gère notamment :

- collision joueur / plateformes ;
- collision joueur / pièces ;
- collision joueur / ennemis ;
- collision joueur / drapeau ;
- chute dans le vide.

---

### 6.9. `render/`

Ce dossier gère l’affichage.

#### `render/renderer.py`

Dessine :

- arrière-plan ;
- plateformes ;
- joueur ;
- ennemis ;
- pièces ;
- drapeau de fin.

#### `render/hud.py`

Affiche :

- score ;
- vies ;
- état du jeu ;
- commande actuelle ;
- état de la webcam ;
- état des doigts.

---

## 7. Installation

### 7.1. Prérequis

Avant de lancer le projet, il faut avoir :

- Python 3.9.7 ;
- une webcam fonctionnelle ;
- un environnement Python propre ;
- les dépendances listées dans `requirements.txt`.

L’utilisation d’un environnement virtuel est fortement recommandée.

---

### 7.2. Création de l’environnement avec Anaconda

```bash
conda create -n webcam_mario python=3.9.7 -y
conda activate webcam_mario
```

---

### 7.3. Installation des dépendances

Depuis le dossier racine du projet :

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

---

## 8. Fichier `requirements.txt`

Le fichier `requirements.txt` recommandé est :

```txt
numpy==1.26.4
mediapipe==0.10.14
opencv-python==4.10.0.84
pygame==2.6.1
```

---

## 9. Lancement du projet

Se placer dans le dossier principal du projet :

```bash
cd "D:\Tech 2 Document\IHM\webcamMario"
```

Lancer le jeu :

```bash
python main.py
```

Si tu utilises Spyder, il est recommandé de redémarrer le kernel avant de relancer le projet, surtout si le nom ou le dossier du projet a changé.

---

## 10. Commandes disponibles

### 10.1. Commandes par les doigts

| Geste | Action |
|------|--------|
| Pouce déployé | Sauter |
| Index déployé | Aller à droite |
| Petit doigt déployé | Aller à gauche |
| Poing fermé | Ne pas bouger |
| Pouce + Index | Sauter + aller à droite |
| Pouce + Petit doigt | Sauter + aller à gauche |

---

### 10.2. Commandes clavier de secours

| Touche | Action |
|-------|--------|
| `A` ou flèche gauche | Aller à gauche |
| `D` ou flèche droite | Aller à droite |
| `Espace` | Sauter |
| `R` | Recommencer |
| `P` | Pause |
| `ESC` | Quitter |

---

## 11. Conseils d’utilisation de la webcam

Pour obtenir une meilleure reconnaissance des gestes :

- utiliser une bonne lumière ;
- éviter les contre-jours ;
- placer toute la main dans le champ de la caméra ;
- éviter que la main cache trop le visage ;
- garder une distance raisonnable entre la main et la webcam ;
- éviter les mouvements trop rapides ;
- commencer par des gestes simples et bien séparés.

La reconnaissance du pouce peut être moins stable que celle de l’index, car son orientation varie davantage.

---

## 12. Fenêtre de debug

Le projet ouvre une fenêtre de debug liée à la webcam.

Cette fenêtre affiche :

- la commande détectée ;
- l’état du pouce ;
- l’état de l’index ;
- l’état du petit doigt ;
- les points de la main détectés par MediaPipe.

Elle permet de savoir si un problème vient :

- du jeu ;
- de la webcam ;
- de MediaPipe ;
- ou de l’analyse géométrique des doigts.

Exemple :

```text
Commande : DROITE
Pouce : replié
Index : déployé
Petit doigt : replié
```

---

## 13. Logique des gestes

La logique de contrôle est volontairement simple.

### 13.1. Pouce

Le pouce sert au saut.

Le saut n’est pas déclenché en continu.  
Il est déclenché uniquement lorsque le pouce passe de l’état replié à l’état déployé.

Cela évite que le personnage saute plusieurs fois si le pouce reste levé.

### 13.2. Index

L’index sert au déplacement vers la droite.

Si l’index est déployé et que le petit doigt ne l’est pas, la commande devient :

```text
DROITE
```

### 13.3. Petit doigt

Le petit doigt sert au déplacement vers la gauche.

Si le petit doigt est déployé et que l’index ne l’est pas, la commande devient :

```text
GAUCHE
```

### 13.4. Poing fermé

Si aucun des trois doigts n’est détecté comme déployé, la commande devient :

```text
NEUTRE
```

### 13.5. Conflit gauche/droite

Si l’index et le petit doigt sont détectés en même temps, le système considère qu’il y a conflit.

Dans ce cas, le déplacement horizontal est annulé.

---

## 14. Dépannage

### 14.1. La webcam ne s’ouvre pas

Vérifier le paramètre suivant dans :

```text
config/settings.py
```

```python
CAMERA_INDEX = 0
```

Si cela ne fonctionne pas, essayer :

```python
CAMERA_INDEX = 1
```

ou :

```python
CAMERA_INDEX = 2
```

---

### 14.2. MediaPipe ne détecte pas la main

Solutions possibles :

- améliorer la lumière ;
- éloigner légèrement la main ;
- vérifier que la main est entièrement visible ;
- éviter les gestes trop proches du visage ;
- relancer le programme.

---

### 14.3. Les gestes sont détectés mais le joueur ne bouge pas correctement

Vérifier d’abord la fenêtre de debug.

Si les doigts ne sont pas correctement reconnus, le fichier à ajuster est :

```text
vision/finger_analyzer.py
```

Il ne faut pas commencer par modifier `player.py`, car le problème vient probablement de la reconnaissance des doigts.

---

### 14.4. Le clavier fonctionne mais pas la webcam

Cela signifie que le jeu Pygame fonctionne correctement, mais que le problème vient probablement de :

- la webcam ;
- OpenCV ;
- MediaPipe ;
- l’environnement Python.

Vérifier les dépendances :

```bash
python -c "import cv2; print(cv2.__version__)"
python -c "import mediapipe as mp; print(mp.__version__)"
python -c "import pygame; print(pygame.version.ver)"
```

---

### 14.5. Erreur liée à NumPy

Si une erreur NumPy apparaît, il est conseillé de recréer un environnement propre :

```bash
conda create -n webcam_mario python=3.9.7 -y
conda activate webcam_mario
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

Éviter d’installer NumPy `2.x` si MediaPipe pose problème.

---

### 14.6. Problème d’importation entre anciens dossiers

Si Python importe un ancien projet, par exemple :

```text
WebcamMario/
```

au lieu de :

```text
webcamMario/
```

il faut :

1. redémarrer le kernel Python ;
2. supprimer les dossiers `__pycache__` ;
3. vérifier que le programme est lancé depuis le bon répertoire.

Commande utile sous PowerShell :

```powershell
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
```

---

## 15. Limites du projet

### 15.1. Limites de MediaPipe

MediaPipe détecte des landmarks, mais ne comprend pas directement les gestes.

Le projet doit donc interpréter manuellement les coordonnées de la main.  
Cela peut produire des erreurs lorsque :

- la main est mal orientée ;
- un doigt est caché ;
- la main est trop proche de la caméra ;
- la lumière est insuffisante ;
- le geste est ambigu.

Le pouce est particulièrement difficile à interpréter, car il ne se plie pas dans le même axe que les autres doigts.

---

### 15.2. Limites d’OpenCV

OpenCV dépend fortement de NumPy.

Une mauvaise combinaison de versions peut provoquer des erreurs d’installation ou d’exécution.  
C’est pourquoi le projet recommande une version stable de NumPy.

---

### 15.3. Limites de Pygame

Pygame est adapté à un prototype 2D simple.

Cependant, il reste limité pour :

- les animations complexes ;
- les rendus professionnels ;
- les effets graphiques avancés ;
- les jeux de grande taille.

Pour un projet professionnel, un moteur comme Godot, Unity ou Phaser serait plus approprié.

---

## 16. Améliorations possibles

Plusieurs améliorations peuvent être ajoutées dans de futures versions :

- ajout de sprites au lieu des formes géométriques ;
- ajout d’animations du joueur ;
- ajout d’effets sonores ;
- ajout d’un menu principal ;
- ajout de plusieurs niveaux ;
- ajout d’un système de difficulté ;
- amélioration de la reconnaissance du pouce ;
- calibration personnalisée des gestes ;
- sauvegarde du meilleur score ;
- ajout d’un mode plein écran ;
- ajout d’un écran de configuration de la caméra.

---

## 17. Bonnes pratiques de maintenance

Pour maintenir correctement le projet :

- ne pas mélanger le code Pygame avec le code MediaPipe ;
- modifier les paramètres globaux dans `config/settings.py` ;
- modifier les règles de reconnaissance des doigts dans `vision/finger_analyzer.py` ;
- modifier les règles de commande dans `controls/hand_controller.py` ;
- modifier l’apparence du jeu dans `render/renderer.py` ;
- modifier les informations affichées dans `render/hud.py`.

Cette séparation rend le projet plus facile à comprendre et à corriger.

---

## 18. Résumé technique

```text
Langage        : Python
Jeu            : Pygame
Vision         : OpenCV + MediaPipe
Contrôle       : Pouce, index, petit doigt
Architecture   : Séparation par responsabilités
Type de projet : Prototype académique IHM
```

---

## 19. Auteur

Projet réalisé dans le cadre d’un travail académique sur l’interaction homme-machine par reconnaissance gestuelle.

**Nom du projet** : webcamMario  
**Type de projet** : Jeu 2D contrôlé par webcam  
**Langage principal** : Python  
**Bibliothèques principales** : MediaPipe, OpenCV, Pygame  

**Auteur** : Jeff Mugaruka Chihyoka  
**Profil** : Ingénieur Civil en Computer Engineering  
**Email** : mugarukachihyoka@gmail.com
