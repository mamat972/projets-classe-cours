"""Scène de jeu : sol, piliers, joueur (déplacement seul) et HUD.
Aucune mécanique de combat : les actions sont seulement détectées pour l'extension."""
import pygame

from core.game import Scene
from core.camera import Camera
from settings import WIDTH, HEIGHT, WORLD_W, WORLD_H, TILE, COLORS
from ui.hud import HUD


class PlayScene(Scene):
    def enter(self):
        self.player = pygame.Vector2(WORLD_W / 2, WORLD_H / 2)
        self.speed = 240
        self.radius = 14
        self.pillars = [pygame.Rect(300, 420, 60, 60), pygame.Rect(840, 420, 60, 60), pygame.Rect(570, 620, 60, 60)]
        self.camera = Camera(WIDTH, HEIGHT, WORLD_W, WORLD_H)
        self.hud = HUD()
        self.hud.show_banner("SALLE 1")

    def _move(self, delta):
        """Déplacement axe par axe, avec collision contre les murs et piliers."""
        r = self.radius
        for axis in ("x", "y"):
            setattr(self.player, axis, getattr(self.player, axis) + getattr(delta, axis))
            self.player.x = max(r, min(WORLD_W - r, self.player.x))
            self.player.y = max(r, min(WORLD_H - r, self.player.y))
            for wall in self.pillars:
                box = pygame.Rect(self.player.x - r, self.player.y - r, 2 * r, 2 * r)
                if not box.colliderect(wall):
                    continue
                if axis == "x":
                    self.player.x = wall.left - r if delta.x > 0 else wall.right + r
                else:
                    self.player.y = wall.top - r if delta.y > 0 else wall.bottom + r

    def update(self, dt):
        inp = self.game.input
        self.hud.update(dt)

        self._move(inp.axis * self.speed * dt)

        if inp.pressed("pause"):
            self.game.switch("menu")

        # Points d'accroche pour les futures mécaniques
        for action in ("attack", "jump", "roll", "parry", "skill"):
            if inp.pressed(action):
                print("[action]", action)

        self.camera.follow(self.player)

    def draw(self, surface):
        surface.fill(COLORS["bg"])
        ox, oy = self.camera.offset.x, self.camera.offset.y

        start_x, start_y = int(ox // TILE), int(oy // TILE)
        for i in range(start_x, start_x + WIDTH // TILE + 2):
            for j in range(start_y, start_y + HEIGHT // TILE + 2):
                color = COLORS["floor_a"] if (i + j) % 2 == 0 else COLORS["floor_b"]
                pygame.draw.rect(surface, color, (i * TILE - ox, j * TILE - oy, TILE, TILE))

        for p in self.pillars:
            pygame.draw.rect(surface, COLORS["pillar"], (p.x - ox, p.y - oy, p.w, p.h))
            pygame.draw.rect(surface, (0, 0, 0), (p.x - ox, p.y - oy, p.w, p.h), 2)

        px, py = self.camera.to_screen(self.player.x, self.player.y)
        pygame.draw.ellipse(surface, (0, 0, 0), (px - 12, py + 6, 24, 10))
        pygame.draw.circle(surface, COLORS["player"], (px, py), self.radius)
        pygame.draw.circle(surface, (0, 0, 0), (px, py), self.radius, 2)

        self.hud.draw(surface)
