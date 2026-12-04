"""Constantes globales du jeu."""

WIDTH, HEIGHT = 960, 540          # fenêtre (16:9)
FPS = 60
TITLE = "Virtual Mirror – Framework"

TILE = 40                         # taille d'une case du sol
WORLD_W, WORLD_H = 1200, 1000     # taille du monde en pixels

COLORS = {
    "bg": (20, 16, 42),
    "floor_a": (43, 63, 85),
    "floor_b": (39, 57, 79),
    "wall": (59, 45, 94),
    "pillar": (181, 128, 63),
    "player": (79, 134, 232),
    "hud_bg": (12, 9, 28, 200),
    "hp": (224, 56, 60),
    "armor": (154, 166, 188),
    "energy": (58, 123, 213),
    "gold": (255, 210, 58),
    "text": (255, 255, 255),
    "text_dim": (216, 212, 238),
    "accent": (127, 212, 255),
}
