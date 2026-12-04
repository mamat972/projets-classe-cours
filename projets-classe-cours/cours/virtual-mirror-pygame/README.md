# Virtual Mirror – Framework Pygame (2D)

Lancer : `pip install pygame` puis `python main.py`

Contrôles : ZQSD / WASD ou flèches pour se déplacer · Espace ou J pour démarrer
Échap : retour au menu. Les actions (J, Espace, Shift, K, E) sont détectées mais sans effet pour l'instant.

Structure : `core/` (boucle, scènes, entrées, caméra), `ui/` (HUD), `scenes/` (menu, jeu), `settings.py` (constantes).
Pour ajouter une mécanique, modifie `scenes/play.py` ou crée une nouvelle `Scene`.
