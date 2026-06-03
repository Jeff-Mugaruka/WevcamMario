"""
controls/keyboard_controller.py

Ce module transforme les touches du clavier en objet Command.

Le clavier est gardé comme moyen de contrôle secondaire.
C'est important pour tester le jeu même si la webcam ou MediaPipe
ne fonctionne pas correctement.
"""

import pygame

from controls.command import Command


class KeyboardController:
    """
    Contrôleur clavier du jeu.
    """

    def __init__(self):
        """
        Initialise le contrôleur clavier.

        Pour le moment, aucune configuration spéciale n'est nécessaire.
        """

        pass

    def get_command(self, events):
        """
        Analyse le clavier et retourne une Command.

        Paramètre :
            events :
                liste des événements Pygame récupérés dans la boucle principale.

        Retour :
            Command :
                commande clavier abstraite.
        """

        command = Command(source="KEYBOARD")

        # ----------------------------------------------------
        # Touches maintenues
        # ----------------------------------------------------
        # pygame.key.get_pressed() permet de savoir quelles touches
        # sont actuellement maintenues enfoncées.
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            command.left = True

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            command.right = True

        # ----------------------------------------------------
        # Touches ponctuelles
        # ----------------------------------------------------
        # Certaines actions ne doivent pas être déclenchées
        # continuellement tant que la touche reste appuyée.
        # Exemple : saut, restart, pause, quitter.
        for event in events:
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:
                    command.jump = True

                if event.key == pygame.K_r:
                    command.restart = True

                if event.key == pygame.K_p:
                    command.pause = True

                if event.key == pygame.K_ESCAPE:
                    command.quit = True

        command.normalize()
        command.update_label()

        return command