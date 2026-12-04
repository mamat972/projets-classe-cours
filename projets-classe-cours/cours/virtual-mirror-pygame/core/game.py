"""Boucle principale et gestion des scènes."""
import pygame

from settings import WIDTH, HEIGHT, FPS, TITLE
from core.input import Input


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.input = Input()
        self.scenes = {}
        self.current = None
        self.running = True

    def add_scene(self, name, scene):
        scene.game = self
        self.scenes[name] = scene

    def switch(self, name):
        if self.current:
            self.current.exit()
        self.current = self.scenes[name]
        self.current.enter()

    def run(self, first_scene):
        self.switch(first_scene)
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
            self.input.update(events)
            if self.current:
                self.current.update(dt)
                self.current.draw(self.screen)
            pygame.display.flip()
        pygame.quit()


class Scene:
    """Classe de base : étendre pour chaque écran."""
    game = None

    def enter(self):
        pass

    def exit(self):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass
