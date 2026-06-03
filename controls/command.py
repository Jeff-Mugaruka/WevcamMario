"""
controls/command.py

Ce module définit la classe Command.

Une commande représente une intention abstraite du joueur :
- aller à gauche ;
- aller à droite ;
- sauter ;
- recommencer ;
- mettre en pause ;
- quitter.

Le joueur ne doit pas savoir si la commande vient :
- du clavier ;
- de MediaPipe ;
- d'une manette ;
- d'un autre contrôleur futur.
"""

from dataclasses import dataclass


@dataclass
class Command:
    """
    Représente une commande de jeu.

    Les attributs sont des booléens pour permettre plusieurs actions
    simultanées.

    Exemple :
        Command(right=True, jump=True)

    signifie :
        aller à droite tout en sautant.
    """

    # Déplacement vers la gauche.
    left: bool = False

    # Déplacement vers la droite.
    right: bool = False

    # Saut.
    jump: bool = False

    # Redémarrage du niveau.
    restart: bool = False

    # Mise en pause.
    pause: bool = False

    # Fermeture du jeu.
    quit: bool = False

    # Source de la commande : KEYBOARD, HAND, MERGED, etc.
    source: str = "NONE"

    # Texte lisible pour le debug ou le HUD.
    label: str = "NEUTRE"

    def normalize(self):
        """
        Corrige les incohérences de commande.

        Exemple :
        Si left=True et right=True en même temps,
        le déplacement horizontal est annulé.
        """

        if self.left and self.right:
            self.left = False
            self.right = False

        return self

    def update_label(self):
        """
        Met à jour le libellé lisible de la commande.
        """

        labels = []

        if self.left:
            labels.append("GAUCHE")

        if self.right:
            labels.append("DROITE")

        if self.jump:
            labels.append("SAUT")

        if self.restart:
            labels.append("RESTART")

        if self.pause:
            labels.append("PAUSE")

        if self.quit:
            labels.append("QUIT")

        if not labels:
            labels.append("NEUTRE")

        self.label = " + ".join(labels)

        return self

    def is_neutral(self):
        """
        Retourne True si aucune action n'est demandée.
        """

        return not (
            self.left
            or self.right
            or self.jump
            or self.restart
            or self.pause
            or self.quit
        )