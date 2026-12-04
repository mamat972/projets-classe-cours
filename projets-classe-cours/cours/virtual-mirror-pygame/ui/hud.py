"""HUD style Soul Knight : barres en haut à gauche, infos en haut à droite."""
import pygame

from settings import COLORS, WIDTH


class HUD:
    def __init__(self):
        self.font = pygame.font.SysFont("couriernew", 16, bold=True)
        self.big = pygame.font.SysFont("couriernew", 32, bold=True)
        self.hp, self.max_hp = 6, 6
        self.armor, self.max_armor = 5, 5
        self.energy, self.max_energy = 100, 100
        self.room = 1
        self.gold = 0
        self.banner_text = ""
        self.banner_time = 0.0

    def show_banner(self, text, duration=2.0):
        self.banner_text = text
        self.banner_time = duration

    def update(self, dt):
        self.banner_time = max(0.0, self.banner_time - dt)

    def _text(self, surface, text, pos, color=COLORS["text"], align="topleft"):
        img = self.font.render(text, True, color)
        shadow = self.font.render(text, True, (0, 0, 0))
        rect = img.get_rect(**{align: pos})
        surface.blit(shadow, rect.move(1, 1))
        surface.blit(img, rect)

    def _bar(self, surface, y, ratio, color, label):
        pygame.draw.rect(surface, color, (14, y + 2, 10, 10))
        pygame.draw.rect(surface, (26, 20, 38), (30, y, 150, 14))
        pygame.draw.rect(surface, color, (30, y, 150 * max(0, min(1, ratio)), 14))
        pygame.draw.rect(surface, (0, 0, 0), (30, y, 150, 14), 1)
        self._text(surface, label, (105, y - 1), align="midtop")

    def draw(self, surface):
        panel = pygame.Surface((190, 70), pygame.SRCALPHA)
        panel.fill(COLORS["hud_bg"])
        surface.blit(panel, (8, 8))
        self._bar(surface, 14, self.hp / self.max_hp, COLORS["hp"], f"{self.hp}/{self.max_hp}")
        self._bar(surface, 34, self.armor / self.max_armor, COLORS["armor"], f"{self.armor}/{self.max_armor}")
        self._bar(surface, 54, self.energy / self.max_energy, COLORS["energy"], f"{int(self.energy)}/{self.max_energy}")

        info = pygame.Surface((120, 60), pygame.SRCALPHA)
        info.fill(COLORS["hud_bg"])
        surface.blit(info, (WIDTH - 128, 8))
        pygame.draw.rect(surface, COLORS["gold"], (WIDTH - 118, 18, 10, 10))
        self._text(surface, str(self.gold), (WIDTH - 102, 14))
        self._text(surface, f"SALLE {self.room}", (WIDTH - 68, 42), COLORS["text_dim"], align="midtop")

        if self.banner_time > 0 and self.banner_text:
            img = self.big.render(self.banner_text, True, COLORS["gold"])
            img.set_alpha(int(255 * min(1.0, self.banner_time * 2)))
            surface.blit(img, img.get_rect(center=(WIDTH // 2, 80)))
