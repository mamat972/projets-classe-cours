"""Lecture des entrées clavier, mappées sur des actions logiques."""
import pygame

KEYMAP = {
    pygame.K_SPACE: "jump",
    pygame.K_j: "attack",
    pygame.K_LSHIFT: "roll",
    pygame.K_k: "parry",
    pygame.K_e: "skill",
    pygame.K_ESCAPE: "pause",
}


class Input:
    def __init__(self):
        self.axis = pygame.Vector2(0, 0)   # direction normalisée
        self.actions = set()               # actions pressées cette frame

    def update(self, events):
        self.actions.clear()
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in KEYMAP:
                self.actions.add(KEYMAP[event.key])

        keys = pygame.key.get_pressed()
        x = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        y = int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN])) - int(bool(keys[pygame.K_w] or keys[pygame.K_UP]))
        self.axis.update(x, y)
        if self.axis.length_squared() > 1:
            self.axis.normalize_ip()

    def pressed(self, action):
        return action in self.actions
