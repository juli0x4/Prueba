import os
import pygame

from config import WINDOW_W, WINDOW_H, C_BG
from ui import draw_top_bar, draw_button, draw_hint


class MenuScene:
    def __init__(self, app):
        self.app = app
        self.options = [
            ("Jugar Nivel 1", lambda: self._start_level("nivel_1.json")),
            ("Jugar Nivel 2", lambda: self._start_level("nivel_2.json")),
            ("Jugar Nivel 3", lambda: self._start_level("nivel_3.json")),
            ("Cargar partida", self._load_save),
            ("Salir", self._quit),
        ]
        self.selected = 0
        self.msg = ""

    def _start_level(self, level_file):
        from scenes.game import GameScene
        path = os.path.join(self.app.base_dir, level_file)
        if os.path.exists(path):
            self.app.set_scene(GameScene(self.app, level_file=level_file, auto_load=False))
        else:
            self.msg = f"Error: No se encuentra {level_file}"
    
    def _load_save(self):
        """Carga la partida automáticamente leyendo el nivel desde el archivo."""
        from scenes.game import GameScene
        import json
        
        save_path = os.path.join(self.app.base_dir, 'saves', 'savegame.json')
        
        if not os.path.exists(save_path):
            self.msg = "❌ NO HAY PARTIDA GUARDADA"
            return

        try:
            with open(save_path, 'r') as f:
                data = json.load(f)
                saved_level = data.get("level_file")
            
            if saved_level:
                self.app.set_scene(GameScene(self.app, level_file=saved_level, auto_load=True))
            else:
                self.msg = "❌ ARCHIVO DE GUARDADO CORRUPTO"
                
        except Exception as e:
            print(f"Error al cargar: {e}")
            self.msg = "❌ ERROR AL LEER EL ARCHIVO"

    def _quit(self):
        self.app.running = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
                self.msg = "" 
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
                self.msg = ""
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
               
                self.options[self.selected][1]()
            elif event.key == pygame.K_ESCAPE:
                self._quit()

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(C_BG)
        # Top bar like Courier
        bar = pygame.Rect(24, 24, WINDOW_W - 48, 88)
        draw_top_bar(surface, bar, "Calabozo Místico", self.app.font_big, "Courier-style UI • ↑/↓ y ENTER", self.app.font,)

        # Buttons
        btn_w, btn_h = 420, 62
        x = WINDOW_W // 2 - btn_w // 2
        y0 = 220
        for i, (label, _) in enumerate(self.options):
            r = pygame.Rect(x, y0 + i * (btn_h + 18), btn_w, btn_h)
            draw_button(surface, r, label, self.app.font_big if i == self.selected else self.app.font, selected=(i == self.selected))

        draw_hint(surface, 24, WINDOW_H - 48, "Controles: WASD/Flechas • F5 Guardar • F9 Cargar • R Replay (al morir/ganar)", self.app.font)
        if self.msg:
            draw_hint(surface, 24, WINDOW_H - 76, self.msg, self.app.font)
