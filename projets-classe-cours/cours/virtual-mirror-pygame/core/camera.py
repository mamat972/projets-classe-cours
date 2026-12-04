"""Caméra 2D qui suit une cible, bornée au monde."""
import pygame


class Camera:
    def __init__(self, screen_w, screen_h, world_w, world_h):
        self.size = pygame.Vector2(screen_w, screen_h)
        self.world = pygame.Vector2(world_w, world_h)
        self.offset = pygame.Vector2(0, 0)

    def follow(self, target):
        self.offset.x = max(0, min(self.world.x - self.size.x, target.x - self.size.x / 2))
        self.offset.y = max(0, min(self.world.y - self.size.y, target.y - self.size.y / 2))

    def to_screen(self, x, y):
        return int(x - self.offset.x), int(y - self.offset.y)
