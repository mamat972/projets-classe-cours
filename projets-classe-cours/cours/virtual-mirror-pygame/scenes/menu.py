"""Écran titre."""
import math
import pygame

from core.game import Scene
from settings import WIDTH, HEIGHT, COLORS


class MenuScene(Scene):
    def enter(self):
        self.time = 0.0
        self.title_font = pygame.font.SysFont("couriernew", 56, bold=True)
        self.font = pygame.font.SysFont("couriernew", 20, bold=True)

    def update(self, dt):
        self.time += dt
        if self.game.input.pressed("attack") or self.game.input.pressed("jump"):
            self.game.switch("play")

    def draw(self, surface):
        surface.fill(COLORS["bg"])
        title = self.title_font.render("VIRTUAL MIRROR", True, COLORS["accent"])
        surface.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        sub = self.font.render("Framework action RPG", True, COLORS["text_dim"])
        surface.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))
        if math.sin(self.time * 4) > 0:
            hint = self.font.render("ESPACE ou J pour jouer", True, COLORS["gold"])
            surface.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))
