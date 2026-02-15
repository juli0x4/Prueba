import os
import sys
import pygame


def asset_path(*parts: str) -> str:
    base = os.path.dirname(__file__)
    return os.path.join(base, 'assets', *parts)


def load_image_robust(filename: str, size=None, exit_on_fail: bool = False) -> pygame.Surface:
    """Load an image from ./assets. If it fails, return a colored placeholder surface."""
    path = asset_path(filename)
    try:
        img = pygame.image.load(path)
        if size is not None:
            img = pygame.transform.smoothscale(img, size)
        return img.convert_alpha()
    except Exception as e:
        print(f"Warning: could not load asset '{filename}': {e}")
        if exit_on_fail:
            pygame.quit()
            sys.exit(f"Missing required asset: {filename}")
        w, h = size if size is not None else (48, 48)
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((200, 80, 80, 255))
        pygame.draw.rect(surf, (10, 10, 10), (0, 0, w, h), 2)
        return surf
