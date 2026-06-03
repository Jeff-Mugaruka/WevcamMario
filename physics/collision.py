"""
physics/collision.py

Ce module gère les collisions du jeu.

Responsabilité :
- collision joueur / plateformes ;
- collision joueur / pièces ;
- collision joueur / ennemis ;
- collision joueur / drapeau de fin ;
- détection de chute dans le vide.

Le joueur ne doit pas gérer seul toutes ces interactions.
Cela permet de garder entities/player.py plus simple.
"""

from config import settings


class CollisionManager:
    """
    Gestionnaire des collisions du jeu.
    """

    def move_player_with_platform_collisions(self, player, platforms):
        """
        Déplace le joueur en tenant compte des collisions avec les plateformes.

        Le déplacement est séparé en deux axes :
        1. déplacement horizontal ;
        2. déplacement vertical.

        Cette séparation rend les collisions plus stables.
        """

        # ----------------------------------------------------
        # Collision horizontale
        # ----------------------------------------------------

        player.rect.x += int(player.vx)

        for platform in platforms:
            if player.rect.colliderect(platform):

                # Le joueur se déplace vers la droite.
                if player.vx > 0:
                    player.rect.right = platform.left

                # Le joueur se déplace vers la gauche.
                elif player.vx < 0:
                    player.rect.left = platform.right

        # Empêche le joueur de sortir du niveau par la gauche.
        if player.rect.left < 0:
            player.rect.left = 0

        # Empêche le joueur de sortir du niveau par la droite.
        if player.rect.right > settings.LEVEL_WIDTH:
            player.rect.right = settings.LEVEL_WIDTH

        # ----------------------------------------------------
        # Collision verticale
        # ----------------------------------------------------

        player.rect.y += int(player.vy)

        # Par défaut, on considère que le joueur n'est pas au sol.
        # S'il touche une plateforme par le haut, on remettra on_ground à True.
        player.on_ground = False

        for platform in platforms:
            if player.rect.colliderect(platform):

                # Le joueur tombe sur une plateforme.
                if player.vy > 0:
                    player.rect.bottom = platform.top
                    player.vy = 0
                    player.on_ground = True

                # Le joueur touche une plateforme par le bas.
                elif player.vy < 0:
                    player.rect.top = platform.bottom
                    player.vy = 0

    def handle_coin_collisions(self, player, level):
        """
        Gère la collecte des pièces.

        Si le joueur touche une pièce :
        - la pièce est marquée comme collectée ;
        - le score du joueur augmente ;
        - la pièce sera ensuite retirée du niveau.
        """

        for coin in level.coins:
            if not coin.collected and player.rect.colliderect(coin.rect):
                points = coin.collect()
                player.add_score(points)

        level.remove_collected_coins()

    def handle_enemy_collisions(self, player, level):
        """
        Gère les collisions entre le joueur et les ennemis.

        Deux cas :
        1. Le joueur tombe sur l'ennemi :
           l'ennemi est éliminé.

        2. Le joueur touche l'ennemi de côté :
           le joueur perd une vie.

        Retour :
            dict :
                informations sur les conséquences de la collision.
        """

        result = {
            "life_lost": False,
            "game_over": False
        }

        for enemy in level.enemies:
            if not enemy.active:
                continue

            if player.rect.colliderect(enemy.rect):

                # ------------------------------------------------
                # Cas 1 : le joueur saute sur l'ennemi.
                # ------------------------------------------------
                # On vérifie que le joueur est en train de tomber
                # et que le bas du joueur est proche du haut de l'ennemi.

                player_is_falling = player.vy > 0
                player_hits_enemy_top = (
                    player.rect.bottom - enemy.rect.top < 22
                )

                if player_is_falling and player_hits_enemy_top:
                    enemy.deactivate()

                    # Petit rebond après avoir touché l'ennemi.
                    player.vy = -10

                    # Bonus de score.
                    player.add_score(25)

                # ------------------------------------------------
                # Cas 2 : collision dangereuse.
                # ------------------------------------------------
                else:
                    result["life_lost"] = True

                    game_over = player.lose_life()

                    if game_over:
                        result["game_over"] = True
                    else:
                        player.reset_position()

                    # On arrête la boucle pour éviter de perdre plusieurs vies
                    # sur une seule frame.
                    break

        level.remove_inactive_enemies()

        return result

    def handle_fall(self, player):
        """
        Vérifie si le joueur est tombé dans le vide.

        Retour :
            dict :
                indique si une vie a été perdue ou si le jeu est terminé.
        """

        result = {
            "life_lost": False,
            "game_over": False
        }

        # Si le joueur descend très en dessous de l'écran,
        # il est considéré comme tombé.
        if player.rect.top > settings.SCREEN_HEIGHT + 200:
            result["life_lost"] = True

            game_over = player.lose_life()

            if game_over:
                result["game_over"] = True
            else:
                player.reset_position()

        return result

    def handle_finish_flag(self, player, level):
        """
        Vérifie si le joueur a atteint le drapeau de fin.

        Retour :
            bool :
                True si le niveau est terminé.
        """

        return player.rect.colliderect(level.finish_flag)

    def update(self, player, level):
        """
        Exécute toutes les collisions nécessaires pour une frame.

        Ordre :
        1. plateformes ;
        2. pièces ;
        3. ennemis ;
        4. chute ;
        5. drapeau de fin.

        Retour :
            dict :
                résumé des événements importants.
        """

        events = {
            "life_lost": False,
            "game_over": False,
            "victory": False
        }

        # Collision joueur / plateformes.
        self.move_player_with_platform_collisions(
            player,
            level.platforms
        )

        # Collision joueur / pièces.
        self.handle_coin_collisions(player, level)

        # Collision joueur / ennemis.
        enemy_result = self.handle_enemy_collisions(player, level)

        if enemy_result["life_lost"]:
            events["life_lost"] = True

        if enemy_result["game_over"]:
            events["game_over"] = True

        # Collision joueur / chute dans le vide.
        fall_result = self.handle_fall(player)

        if fall_result["life_lost"]:
            events["life_lost"] = True

        if fall_result["game_over"]:
            events["game_over"] = True

        # Collision joueur / fin de niveau.
        if self.handle_finish_flag(player, level):
            events["victory"] = True

        return events