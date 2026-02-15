import pygame
from config import (
    C_PANEL, C_PANEL_BORDER, C_TEXT, C_TEXT_DIM,
)


def draw_panel(surface: pygame.Surface, rect: pygame.Rect, title: str, font_big, font):
    """Right panel with Courier-like style."""
    pygame.draw.rect(surface, C_PANEL, rect)
    pygame.draw.rect(surface, C_PANEL_BORDER, rect, 2)
    if title:
        t = font_big.render(title, True, C_TEXT)
        surface.blit(t, (rect.x + 20, rect.y + 16))
        pygame.draw.line(surface, (60, 70, 80), (rect.x + 20, rect.y + 56), (rect.right - 20, rect.y + 56), 1)


def draw_top_bar(surface: pygame.Surface, rect: pygame.Rect, title: str, font_big, subtitle: str, font):
    pygame.draw.rect(surface, C_PANEL, rect)
    pygame.draw.rect(surface, (60, 70, 80), rect, 2)
    t = font_big.render(title, True, C_TEXT)
    surface.blit(t, (rect.x + 18, rect.y + 12))
    if subtitle:
        s = font.render(subtitle, True, C_TEXT_DIM)
        surface.blit(s, (rect.x + 18, rect.y + 44))


def draw_button(surface: pygame.Surface, rect: pygame.Rect, text: str, font, selected: bool = False):
    bg = (55, 65, 76) if selected else (35, 40, 46)
    border = (255, 255, 0) if selected else (80, 90, 100)
    pygame.draw.rect(surface, bg, rect, border_radius=10)
    pygame.draw.rect(surface, border, rect, 2, border_radius=10)
    label = font.render(text, True, C_TEXT)
    surface.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))


def draw_hint(surface: pygame.Surface, x: int, y: int, text: str, font):
    s = font.render(text, True, C_TEXT_DIM)
    surface.blit(s, (x, y))


def draw_shadowed_round_rect(surface: pygame.Surface, rect: pygame.Rect, color, shadow_offset=(4, 4), shadow_color=(0, 0, 0, 120), radius=10, border_color=None, border_width=0):
    """Draw rounded rect with a subtle shadow."""
    if shadow_color is not None:
        shadow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(shadow, shadow_color, shadow.get_rect(), border_radius=radius)
        surface.blit(shadow, (rect.x + shadow_offset[0], rect.y + shadow_offset[1]))
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color and border_width > 0:
        pygame.draw.rect(surface, border_color, rect, border_width, border_radius=radius)

def draw_controls_list(surface, x, y, font, font_small):
    """Dibuja una lista de controles estilizada."""
    controles = [
        ("WASD / Flechas", "Moverse"),
        ("F5", "Guardar Partida"),
        ("F9", "Cargar Partida"),
        ("F6 / F10", "Exportar/Cargar Replay"),
        ("ESC", "Volver al Menú")
    ]
    
    header = font.render("CONTROLES", True, (255, 255, 255))
    surface.blit(header, (x, y))
    pygame.draw.line(surface, (60, 70, 80), (x, y + 35), (x + 150, y + 35), 2)
    
    curr_y = y + 55
    for tecla, accion in controles:
        txt_tecla = font_small.render(tecla, True, (255, 215, 0)) 
        surface.blit(txt_tecla, (x, curr_y))
        txt_accion = font_small.render(f"  {accion}", True, C_TEXT_DIM)
        surface.blit(txt_accion, (x, curr_y + 22))
        curr_y += 55
