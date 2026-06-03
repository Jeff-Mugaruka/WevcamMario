"""
controls/input_manager.py

Ce module fusionne plusieurs sources de commandes.

Exemples :
- commande clavier ;
- commande main ;
- commande manette plus tard.

Le reste du jeu ne reçoit qu'une seule commande finale.
"""

from controls.command import Command


class InputManager:
    """
    Fusionne plusieurs commandes en une commande finale.
    """

    def __init__(self):
        """
        Initialise le gestionnaire d'entrées.
        """

        self.current_command = Command(source="NONE", label="NEUTRE")

    def merge_commands(self, *commands):
        """
        Fusionne plusieurs objets Command.

        Exemple :
            clavier : SAUT
            main    : DROITE

            résultat : SAUT + DROITE
        """

        merged = Command(source="MERGED")

        for command in commands:
            if command is None:
                continue

            # Fusion des actions de déplacement.
            merged.left = merged.left or command.left
            merged.right = merged.right or command.right
            merged.jump = merged.jump or command.jump

            # Fusion des actions système.
            merged.restart = merged.restart or command.restart
            merged.pause = merged.pause or command.pause
            merged.quit = merged.quit or command.quit

        # Correction des conflits gauche/droite.
        merged.normalize()

        # Mise à jour du libellé lisible.
        merged.update_label()

        self.current_command = merged

        return merged