"""
core/game.py

Ce module contient la classe Game.

Version actuelle :
- une seule fenêtre Pygame principale ;
- zone gauche pour le jeu ;
- zone droite pour la webcam intégrée ;
- fenêtre redimensionnable ;
- chronomètre de 5 minutes ;
- game over si le temps arrive à 0 avant la fin du niveau.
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
from render.camera_panel import CameraPanel


class Game:
    """
    Classe principale du projet webcamMario.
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
            (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT),
            pygame.RESIZABLE
        )

        pygame.display.set_caption("webcamMario - Jeu + Camera integree")

        self.clock = pygame.time.Clock()

        # Surface logique interne du jeu.
        # Le jeu est dessiné ici puis redimensionné dans la zone gauche.
        self.game_surface = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )

        # ----------------------------------------------------
        # État du jeu
        # ----------------------------------------------------

        self.state = GameState.RUNNING

        # ----------------------------------------------------
        # Chronomètre
        # ----------------------------------------------------

        # Temps restant avant la fin du niveau.
        self.remaining_time = settings.GAME_DURATION_SECONDS

        # Durée réelle d'une frame en secondes.
        self.delta_time = 0

        # ----------------------------------------------------
        # Contrôleurs d'entrée
        # ----------------------------------------------------

        self.input_manager = InputManager()
        self.keyboard_controller = KeyboardController()

        # Le contrôleur main peut échouer si la webcam ou MediaPipe
        # n'est pas disponible. Dans ce cas, le clavier reste utilisable.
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
        self.camera_panel = CameraPanel()

        # Position horizontale de la caméra du jeu.
        self.camera_x = 0

        # Dernière commande finale.
        self.current_command = Command(source="NONE", label="NEUTRE")

    def _initialize_hand_controller(self):
        """
        Initialise le contrôleur main.

        Retourne None si la webcam ou MediaPipe ne peut pas être lancé.
        """

        try:
            from controls.hand_controller import HandController

            return HandController(
                camera_index=settings.CAMERA_INDEX,
                show_debug=False
            )

        except Exception as error:
            print("Controle main indisponible.")
            print("Cause :", error)
            print("Le jeu continuera avec le clavier uniquement.")

            return None

    def get_layout_rects(self):
        """
        Calcule les deux zones principales de la fenêtre :

        - zone gauche : jeu ;
        - zone droite : webcam.
        """

        window_width, window_height = self.screen.get_size()

        camera_width = int(window_width * settings.CAMERA_PANEL_RATIO)

        camera_width = max(settings.CAMERA_PANEL_MIN_WIDTH, camera_width)
        camera_width = min(settings.CAMERA_PANEL_MAX_WIDTH, camera_width)

        # Sécurité : garder une largeur minimale pour le jeu.
        if window_width - camera_width < 500:
            camera_width = max(250, window_width - 500)

        game_width = window_width - camera_width

        game_rect = pygame.Rect(
            0,
            0,
            game_width,
            window_height
        )

        camera_rect = pygame.Rect(
            game_width,
            0,
            camera_width,
            window_height
        )

        return game_rect, camera_rect

    def fit_game_surface_rect(self, target_rect):
        """
        Calcule le rectangle dans lequel la surface du jeu doit être affichée.

        Le but est de garder les proportions du jeu sans déformation.
        """

        source_width = settings.SCREEN_WIDTH
        source_height = settings.SCREEN_HEIGHT

        scale = min(
            target_rect.width / source_width,
            target_rect.height / source_height
        )

        new_width = int(source_width * scale)
        new_height = int(source_height * scale)

        x = target_rect.x + (target_rect.width - new_width) // 2
        y = target_rect.y + (target_rect.height - new_height) // 2

        return pygame.Rect(x, y, new_width, new_height)

    def reset_game(self):
        """
        Réinitialise complètement la partie.

        Cette méthode est appelée lorsque l'utilisateur appuie sur R.
        Elle remet aussi le chronomètre à 5 minutes.
        """

        self.player.reset_full()
        self.level.reset()
        self.state = GameState.RUNNING

        # Réinitialisation du chronomètre.
        self.remaining_time = settings.GAME_DURATION_SECONDS

    def toggle_pause(self):
        """
        Active ou désactive la pause.
        """

        if self.state == GameState.RUNNING:
            self.state = GameState.PAUSED

        elif self.state == GameState.PAUSED:
            self.state = GameState.RUNNING

    def update_timer(self):
        """
        Met à jour le compte à rebours.

        Le temps diminue uniquement lorsque le jeu est en cours.
        Si le temps arrive à 0, le jeu passe en GAME_OVER.
        """

        if self.state != GameState.RUNNING:
            return

        self.remaining_time -= self.delta_time

        if self.remaining_time <= 0:
            self.remaining_time = 0
            self.state = GameState.GAME_OVER

    def compute_camera(self):
        """
        Calcule la position horizontale de la caméra du jeu.

        Le calcul se fait sur la résolution logique interne du jeu.
        """

        self.camera_x = self.player.rect.centerx - settings.SCREEN_WIDTH // 2

        if self.camera_x < 0:
            self.camera_x = 0

        max_camera_x = settings.LEVEL_WIDTH - settings.SCREEN_WIDTH

        if self.camera_x > max_camera_x:
            self.camera_x = max_camera_x

    def read_inputs(self, events):
        """
        Lit les entrées clavier et main, puis retourne la commande finale.
        """

        keyboard_command = self.keyboard_controller.get_command(events)

        if self.hand_controller is not None:
            hand_command = self.hand_controller.get_command()
        else:
            hand_command = Command(source="HAND_DISABLED", label="NEUTRE")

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
        5. gérer la victoire ou le game over ;
        6. mettre à jour le chronomètre.
        """

        self.player.apply_command(command)
        self.player.apply_gravity()

        self.level.update_enemies()

        collision_events = self.collision_manager.update(
            self.player,
            self.level
        )

        if collision_events["game_over"]:
            self.state = GameState.GAME_OVER
            return

        if collision_events["victory"]:
            self.state = GameState.VICTORY
            return

        # Le chrono continue seulement si le joueur n'a pas gagné
        # et si le jeu n'est pas terminé.
        self.update_timer()

    def render_game_surface(self):
        """
        Dessine le jeu sur la surface logique interne.
        """

        self.compute_camera()

        self.renderer.draw_world(
            screen=self.game_surface,
            level=self.level,
            player=self.player,
            camera_x=self.camera_x
        )

        finger_state = None

        if self.hand_controller is not None:
            finger_state = self.hand_controller.last_finger_state

        self.hud.draw(
            screen=self.game_surface,
            player=self.player,
            command=self.current_command,
            game_state=self.state,
            finger_state=finger_state,
            hand_available=self.hand_controller is not None,
            remaining_time=self.remaining_time
        )

        if self.state == GameState.PAUSED:
            self.renderer.draw_message(
                self.game_surface,
                "PAUSE",
                "Appuie sur P pour reprendre"
            )

        elif self.state == GameState.GAME_OVER:
            self.renderer.draw_message(
                self.game_surface,
                "GAME OVER",
                "Appuie sur R pour recommencer"
            )

        elif self.state == GameState.VICTORY:
            self.renderer.draw_message(
                self.game_surface,
                "NIVEAU TERMINE",
                "Appuie sur R pour rejouer"
            )

    def render(self):
        """
        Dessine une frame complète de la fenêtre principale.
        """

        game_rect, camera_rect = self.get_layout_rects()

        self.screen.fill(settings.BLACK)

        # Dessin du jeu sur la surface logique.
        self.render_game_surface()

        # Redimensionnement du jeu dans la zone gauche.
        fitted_game_rect = self.fit_game_surface_rect(game_rect)

        scaled_game_surface = pygame.transform.smoothscale(
            self.game_surface,
            (fitted_game_rect.width, fitted_game_rect.height)
        )

        self.screen.blit(scaled_game_surface, fitted_game_rect)

        # Dessin du panneau webcam à droite.
        self.camera_panel.draw(
            screen=self.screen,
            panel_rect=camera_rect,
            hand_controller=self.hand_controller
        )

        pygame.display.flip()

    def handle_resize_event(self, event):
        """
        Gère le redimensionnement de la fenêtre principale.
        """

        new_width = max(settings.MIN_WINDOW_WIDTH, event.w)
        new_height = max(settings.MIN_WINDOW_HEIGHT, event.h)

        self.screen = pygame.display.set_mode(
            (new_width, new_height),
            pygame.RESIZABLE
        )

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
            # delta_time contient la durée réelle de la frame en secondes.
            self.delta_time = self.clock.tick(settings.FPS) / 1000

            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.state = GameState.QUIT

                elif event.type == pygame.VIDEORESIZE:
                    self.handle_resize_event(event)

            command = self.read_inputs(events)

            should_continue_frame = self.handle_system_commands(command)

            if self.state == GameState.QUIT:
                running = False

            if should_continue_frame and self.state == GameState.RUNNING:
                self.update_gameplay(command)

            if self.state != GameState.QUIT:
                self.render()

        self.release_resources()
        sys.exit()