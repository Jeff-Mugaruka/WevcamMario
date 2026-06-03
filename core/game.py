"""
core/game.py

Ce module contient la classe Game.

Responsabilité :
- initialiser Pygame ;
- initialiser les contrôleurs ;
- créer le joueur et le niveau ;
- gérer la boucle principale ;
- mettre à jour le jeu ;
- afficher le jeu ;
- libérer proprement les ressources.

C'est l'orchestrateur principal du projet.
"""

import sys
import pygame

from config import settings

from core.game_state import GameState

from controls.command import Command
from controls.input_manager import InputManager
from controls.keyboard_controller import KeyboardController

from entities.player import Player
from entities.level import Level

from physics.collision import CollisionManager

from render.renderer import Renderer
from render.hud import HUD


class Game:
    """
    Classe principale du projet WebcamMario.
    """

    def __init__(self):
        """
        Initialise tous les composants principaux du jeu.
        """

        # ----------------------------------------------------
        # Initialisation Pygame
        # ----------------------------------------------------

        pygame.init()

        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )

        pygame.display.set_caption("WebcamMario - Controle par doigts")

        self.clock = pygame.time.Clock()

        # ----------------------------------------------------
        # État du jeu
        # ----------------------------------------------------

        self.state = GameState.RUNNING

        # ----------------------------------------------------
        # Contrôleurs d'entrée
        # ----------------------------------------------------

        self.input_manager = InputManager()
        self.keyboard_controller = KeyboardController()

        # Le contrôleur main est initialisé séparément.
        # Cela permet au jeu de fonctionner même si MediaPipe ou la webcam échoue.
        self.hand_controller = self._initialize_hand_controller()

        # ----------------------------------------------------
        # Objets du jeu
        # ----------------------------------------------------

        self.player = Player()
        self.level = Level()
        self.collision_manager = CollisionManager()

        # ----------------------------------------------------
        # Affichage
        # ----------------------------------------------------

        self.renderer = Renderer()
        self.hud = HUD()

        # Position horizontale de la caméra.
        self.camera_x = 0

        # Dernière commande finale.
        self.current_command = Command(source="NONE", label="NEUTRE")

    def _initialize_hand_controller(self):
        """
        Initialise le contrôleur main.

        Le contrôleur main dépend de :
        - OpenCV ;
        - MediaPipe ;
        - la webcam.

        Ces éléments peuvent échouer selon l'environnement.
        On isole donc cette initialisation pour ne pas bloquer le jeu.
        """

        try:
            from controls.hand_controller import HandController

            return HandController(
                camera_index=settings.CAMERA_INDEX,
                show_debug=settings.SHOW_DEBUG_CAMERA
            )

        except Exception as error:
            print("Controle main indisponible.")
            print("Cause :", error)
            print("Le jeu continuera avec le clavier uniquement.")

            return None

    def reset_game(self):
        """
        Réinitialise complètement la partie.

        Cette méthode est appelée lorsque l'utilisateur appuie sur R.
        """

        self.player.reset_full()
        self.level.reset()
        self.state = GameState.RUNNING

    def toggle_pause(self):
        """
        Active ou désactive la pause.
        """

        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED

        elif self.state == GameState.PAUSED:
            self.state = GameState.RUNNING

    def compute_camera(self):
        """
        Calcule la position horizontale de la caméra.

        Le joueur reste globalement centré à l'écran,
        sauf au début et à la fin du niveau.
        """

        self.camera_x = self.player.rect.centerx - settings.SCREEN_WIDTH // 2

        # Empêche la caméra d'aller avant le début du niveau.
        if self.camera_x < 0:
            self.camera_x = 0

        # Empêche la caméra d'aller au-delà de la fin du niveau.
        max_camera_x = settings.LEVEL_WIDTH - settings.SCREEN_WIDTH

        if self.camera_x > max_camera_x:
            self.camera_x = max_camera_x

    def read_inputs(self, events):
        """
        Lit les entrées clavier et main, puis retourne la commande finale.
        """

        # Commande clavier.
        keyboard_command = self.keyboard_controller.get_command(events)

        # Commande main.
        if self.hand_controller is not None:
            hand_command = self.hand_controller.get_command()
        else:
            hand_command = Command(source="HAND_DISABLED", label="NEUTRE")

        # Fusion clavier + main.
        final_command = self.input_manager.merge_commands(
            keyboard_command,
            hand_command
        )

        self.current_command = final_command

        return final_command

    def handle_system_commands(self, command):
        """
        Gère les commandes système :
        - quitter ;
        - recommencer ;
        - pause.

        Retour :
            bool :
                True si le jeu doit continuer la mise à jour normale.
                False si la commande système interrompt la frame.
        """

        if command.quit:
            self.state = GameState.QUIT
            return False

        if command.restart:
            self.reset_game()
            return False

        if command.pause:
            self.toggle_pause()
            return False

        return True

    def update_gameplay(self, command):
        """
        Met à jour la logique du jeu lorsque l'état est RUNNING.

        Ordre :
        1. appliquer la commande au joueur ;
        2. appliquer la gravité ;
        3. mettre à jour les ennemis ;
        4. gérer les collisions ;
        5. mettre à jour l'état du jeu.
        """

        # Application de la commande au joueur.
        self.player.apply_command(command)

        # Application de la gravité.
        self.player.apply_gravity()

        # Mise à jour des ennemis.
        self.level.update_enemies()

        # Gestion des collisions.
        collision_events = self.collision_manager.update(
            self.player,
            self.level
        )

        if collision_events["game_over"]:
            self.state = GameState.GAME_OVER

        elif collision_events["victory"]:
            self.state = GameState.VICTORY

    def render(self):
        """
        Dessine une frame complète du jeu.
        """

        # Calcul de la caméra.
        self.compute_camera()

        # Dessin du monde.
        self.renderer.draw_world(
            screen=self.screen,
            level=self.level,
            player=self.player,
            camera_x=self.camera_x
        )

        # État des doigts pour le HUD.
        finger_state = None

        if self.hand_controller is not None:
            finger_state = self.hand_controller.last_finger_state

        # Dessin du HUD.
        self.hud.draw(
            screen=self.screen,
            player=self.player,
            command=self.current_command,
            game_state=self.state,
            finger_state=finger_state,
            hand_available=self.hand_controller is not None
        )

        # Messages selon l'état du jeu.
        if self.state == GameState.PAUSED:
            self.renderer.draw_message(
                self.screen,
                "PAUSE",
                "Appuie sur P pour reprendre"
            )

        elif self.state == GameState.GAME_OVER:
            self.renderer.draw_message(
                self.screen,
                "GAME OVER",
                "Appuie sur R pour recommencer"
            )

        elif self.state == GameState.VICTORY:
            self.renderer.draw_message(
                self.screen,
                "NIVEAU TERMINE",
                "Appuie sur R pour rejouer"
            )

        # Mise à jour de l'écran.
        pygame.display.flip()

    def release_resources(self):
        """
        Libère proprement les ressources externes.
        """

        if self.hand_controller is not None:
            self.hand_controller.release()

        pygame.quit()

    def run(self):
        """
        Lance la boucle principale du jeu.
        """

        running = True

        while running:
            # Limitation des FPS.
            self.clock.tick(settings.FPS)

            # Lecture des événements Pygame.
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.state = GameState.QUIT

            # Lecture des commandes.
            command = self.read_inputs(events)

            # Gestion des commandes système.
            should_continue_frame = self.handle_system_commands(command)

            if self.state == GameState.QUIT:
                running = False

            # Mise à jour du gameplay uniquement si le jeu est actif.
            if should_continue_frame and self.state == GameState.RUNNING:
                self.update_gameplay(command)

            # Affichage de la frame.
            if self.state != GameState.QUIT:
                self.render()

        # Fermeture propre.
        self.release_resources()

        sys.exit()