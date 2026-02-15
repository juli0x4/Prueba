import os
import sys
import pygame

from config import WINDOW_W, WINDOW_H, FPS, C_BG
from scenes.menu import MenuScene


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Calabozo Místico")
        self.base_dir = os.path.dirname(__file__)
        # Ensure relative file loading works (levels, saves)
        os.chdir(self.base_dir)

        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        self.clock = pygame.time.Clock()

        # Fonts (Courier-like)
        self.font = pygame.font.SysFont("Arial", 20)
        self.font_big = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_huge = pygame.font.SysFont("Arial", 64, bold=True)

        self.running = True
        self.scene = MenuScene(self)

    def set_scene(self, scene):
        self.scene = scene

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    if hasattr(self.scene, 'handle_event'):
                        self.scene.handle_event(event)

            if hasattr(self.scene, 'update'):
                self.scene.update(dt)

            self.scene.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    App().run()
