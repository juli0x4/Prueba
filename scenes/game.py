import json
import os
import time
import pygame

from config import (
    WINDOW_W, WINDOW_H, PANEL_W, MARGIN, TOP_BAR_H,
    C_BG, C_TEXT, C_TEXT_DIM,
    C_FLOOR, C_FLOOR_GRID, C_WALL, C_WALL_DARK,
    C_DOOR_LOCKED, C_DOOR_OPEN, C_KEY,
    C_DRAGON_A, C_DRAGON_B, C_DRAGON_C,
    REQUIRED_KEYS, DRAGON_MOVE_INTERVAL, REPLAY_STEP_INTERVAL,
)
from resources import load_image_robust
from ui import draw_panel, draw_top_bar, draw_hint, draw_shadowed_round_rect

from save_load import save_game, load_game
from replay import ReplayLog, save_replay, load_replay as load_replay_file
from entidades import DragonA, DragonB, DragonC

class GameScene:
    def __init__(self, app, level_file: str, auto_load: bool = False):
        self.app = app
        self.base_dir = app.base_dir

        self.level_file = os.path.basename(level_file)
        self.level_data = self._load_level_file(os.path.join(self.base_dir, level_file))
    
        # Extraer datos del nivel
        self.rows = self.level_data['dimensions']['rows']
        self.cols = self.level_data['dimensions']['cols']
    
        # Convertir mapa a matriz numérica
        self.grid_map = []
        for row_str in self.level_data['map_layout']:
            self.grid_map.append([int(char) for char in row_str])
    
        # Estado inicial del juego
        self.player_pos = list(self.level_data['start_player'])
        self.door_position = list(self.level_data['door'])
        self.keys_positions = [list(k) for k in self.level_data['keys']]
        self.keys_collected = 0
    
        self.dragons = []
        for d in self.level_data['start_dragons']:
            self._add_dragon_by_type(d['pos'], d['type'])

        self.save_path = os.path.join(self.base_dir, 'saves', 'savegame.json')
        self.replay_path = os.path.join(self.base_dir, 'saves', 'replay.json')

        self.running = True
        self.game_over = False
        self.victory = False
        self.in_replay = False
        self.replay_paused = False 

        self.player_dir = (0, 0) 
        self._last_dragon_move = time.time()
        self._last_replay_step = time.time()
        self.replay_idx = 0

        self.toast = ""
        self.toast_until = 0.0

        from config import DRAGON_A_IMG, DRAGON_B_IMG, DRAGON_C_IMG
        self.dragon_images = {}
        try:
            self.dragon_images['A'] = pygame.image.load(DRAGON_A_IMG).convert_alpha()
            self.dragon_images['B'] = pygame.image.load(DRAGON_B_IMG).convert_alpha()
            self.dragon_images['C'] = pygame.image.load(DRAGON_C_IMG).convert_alpha()
        except Exception as e:
            print(f"Aviso: Fallback de colores para dragones: {e}")
            import config as cfg
            for t, col in [('A', cfg.C_DRAGON_A), ('B', cfg.C_DRAGON_B), ('C', cfg.C_DRAGON_C)]:
                surf = pygame.Surface((32, 32))
                surf.fill(col)
                self.dragon_images[t] = surf

        self.player_img = load_image_robust('mensajero.png')
        self._scaled_dragons = {} 
    
        self.history = ReplayLog()
        self._history_list = None  
        self.turn_counter = 0
        self.record_state()

        if auto_load:
            self.load_game()

    def _add_dragon_by_type(self, pos, d_type):
        """Helper para instanciar el dragón correcto según su tipo."""
        if d_type == 'A':
            self.dragons.append(DragonA(pos, 'A'))
        elif d_type == 'B':
            self.dragons.append(DragonB(pos, 'B'))
        elif d_type == 'C':
            self.dragons.append(DragonC(pos, 'C'))

    def record_state(self):
        state = {
            'turn': self.turn_counter,
            'player_pos': list(self.player_pos),
            'dragons': [[d.pos[0], d.pos[1]] for d in self.dragons],
            'keys_remaining': [k[:] for k in self.keys_positions],
            'keys_collected': int(self.keys_collected),
            'door_open': bool(self.keys_collected == REQUIRED_KEYS),
            'victory': bool(self.victory),
            'game_over': bool(self.game_over),
        }
        self.history.append(state)
        self.turn_counter += 1
        self._history_list = None

    def _load_level_file(self, filename: str) -> dict:
        if not os.path.exists(filename):
            raise FileNotFoundError(f"El archivo {filename} no existe.")
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_game(self):
        if self.game_over or self.victory:
            self._toast("⚠️ NO PUEDES GUARDAR CON LA PARTIDA FINALIZADA")
            return
        os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
        
        game_state = {
            "level_file": self.level_file,
            "player_pos": list(self.player_pos),
            "player_dir": list(self.player_dir) if hasattr(self, 'player_dir') else [0, 0],
            "dragons": [{"type": d.type, "pos": list(d.pos)} for d in self.dragons],
            "keys_remaining": [list(k) for k in self.keys_positions],
            "keys_collected": self.keys_collected,
            "door_position": list(self.door_position),
            "game_over": self.game_over,
            "victory": self.victory
        }
        
        if save_game(game_state, self.save_path):
            self._toast("✅ PARTIDA GUARDADA EXITOSAMENTE")
        else:
            self._toast("❌ ERROR AL GUARDAR PARTIDA")

    def load_game(self):
        from save_load import load_game as fetch_data
        state = fetch_data(self.save_path)
        
        if state:
            self.player_pos = list(state["player_pos"])
            self.keys_positions = [list(k) for k in state["keys_remaining"]]
            self.keys_collected = state["keys_collected"]
            self.door_position = list(state["door_position"])
            self.game_over = state.get("game_over", False)
            self.victory = state.get("victory", False)
            
            self.dragons = []
            for d in state["dragons"]:
                self._add_dragon_by_type(d["pos"], d["type"])
            
            # Limpiamos el replay para la nueva sesión
            self.in_replay = False
            self.history = ReplayLog()
            self.turn_counter = 0 
            self.record_state()
            
            self._toast("💾 PARTIDA CARGADA EXITOSAMENTE")
        else:
            self._toast("⚠️ NO SE ENCONTRÓ PARTIDA GUARDADA")

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN: return

        # --- LÓGICA DE REPLAY ---
        if self.in_replay:
            h_list = self._get_history_list()
            acciones_rep = {
                pygame.K_RIGHT: lambda: (setattr(self, 'replay_paused', True), 
                                         setattr(self, 'replay_idx', min(self.replay_idx + 1, len(h_list)-1))),
                pygame.K_LEFT:  lambda: (setattr(self, 'replay_paused', True), 
                                         setattr(self, 'replay_idx', max(self.replay_idx - 1, 0))),
                pygame.K_SPACE: lambda: setattr(self, 'replay_paused', not self.replay_paused),
                pygame.K_ESCAPE: lambda: self.app.set_scene(__import__('scenes.menu', fromlist=['MenuScene']).MenuScene(self.app))
            }
            acciones_rep.get(event.key, lambda: None)()
            return

        # --- LÓGICA DE JUEGO ---
        movimientos = {
            pygame.K_UP: (-1, 0), pygame.K_w: (-1, 0),
            pygame.K_DOWN: (1, 0), pygame.K_s: (1, 0),
            pygame.K_LEFT: (0, -1), pygame.K_a: (0, -1),
            pygame.K_RIGHT: (0, 1), pygame.K_d: (0, 1)
        }

        def validated_load():
            if os.path.exists(self.save_path):
                try:
                    with open(self.save_path, 'r') as f:
                        import json
                        data = json.load(f)
                        saved_level = data.get("level_file")
                        
                        if saved_level == self.level_file:
                            self.load_game()
                            self._toast("📂 PARTIDA CARGADA")
                        else:
                            # Formateamos el nombre para que se vea mejor (ej: nivel_2.json -> NIVEL 2)
                            nombre_limpio = saved_level.replace(".json", "").replace("_", " ").upper()
                            self._toast(f"❌ ERROR: EL SAVE ES DEL {nombre_limpio}")
                except Exception as e:
                    self._toast("❌ ERROR AL LEER ARCHIVO")
            else:
                self._toast("❓ NO HAY PARTIDA GUARDADA")

        sistema = {
            pygame.K_F5: self.save_game,
            pygame.K_F9: validated_load, 
            pygame.K_r:  lambda: self.start_replay() if self.game_over else None,
            pygame.K_n:  lambda: self.app.set_scene(self.__class__(self.app, self.level_file)) if self.game_over else None,
            pygame.K_ESCAPE: lambda: self.app.set_scene(__import__('scenes.menu', fromlist=['MenuScene']).MenuScene(self.app))
        }

        if event.key in movimientos and not self.game_over:
            self.move_player(*movimientos[event.key])
        else:
            sistema.get(event.key, lambda: None)()

    def update(self, dt):
        now = time.time()
        if self.in_replay:
            if not self.replay_paused and now - self._last_replay_step >= REPLAY_STEP_INTERVAL:
                h_list = self._get_history_list()
                if self.replay_idx < len(h_list) - 1:
                    self.replay_idx += 1
                    self._last_replay_step = now
                else:
                    self.replay_paused = True # Pausar al llegar al final
            return

        if not self.game_over and now - self._last_dragon_move >= DRAGON_MOVE_INTERVAL:
            self.update_dragons()
            self._last_dragon_move = now

    def move_player(self, dr, dc):
        nr, nc = self.player_pos[0] + dr, self.player_pos[1] + dc
        if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid_map[nr][nc] != 1:
            self.player_pos = [nr, nc]
            self.player_dir = (dr, dc)
            self.check_interactions()
            

            if not self.game_over: 
                self.record_state()

    def check_interactions(self):
        # Llaves
        if self.player_pos == self.door_position and self.keys_collected == REQUIRED_KEYS:
            self.game_over = True
            self.victory = True
            self._toast("¡Victoria!")
            self.record_state() 
            return 

        # --- Llaves ---
        if self.player_pos in self.keys_positions:
            self.keys_positions.remove(self.player_pos)
            self.keys_collected += 1
            self._toast(f"Llave obtenida ({self.keys_collected}/{REQUIRED_KEYS})")

        # --- Colisión contra dragones 
        p_tuple = tuple(self.player_pos)
        for d in self.dragons:
            if tuple(d.pos) == p_tuple:
                self.game_over = True
                self.victory = False
                self._toast("¡Atrapado!")
                self.record_state() 
                return

    def update_dragons(self):
        if self.game_over: return

        state = { "grid": self.grid_map, "rows": self.rows, "cols": self.cols,
                  "player_pos": self.player_pos, "player_dir": self.player_dir, "occupied": [] }

        for dragon in self.dragons:
            dragon.update(state)

        for dragon in self.dragons:
            if tuple(dragon.pos) == tuple(self.player_pos):
                self.game_over = True
                self.victory = False
                self._toast("¡Un dragón te ha atrapado!")
                break 
    
        self.record_state() 

    def _get_history_list(self):
        if self._history_list is None: self._history_list = self.history.to_list()
        return self._history_list

    def start_replay(self):
        h_list = self._get_history_list()
        if not h_list: return
        
        self.in_replay = True
        self.replay_paused = False 
        self.replay_idx = 0
        self._last_replay_step = time.time()
        self._toast("REPLAY: Espacio p/ Pausar, Flechas p/ Navegar", 10.0)

    # --- Renderizado ---
    def _compute_board_geometry(self):
        left_w = WINDOW_W - PANEL_W - (MARGIN * 3)
        left_h = WINDOW_H - (MARGIN * 2) - TOP_BAR_H
        cell = max(28, min(int(left_w / self.cols), int(left_h / self.rows), 64))
        bx = MARGIN + (left_w - self.cols * cell) // 2
        by = MARGIN + TOP_BAR_H + (left_h - self.rows * cell) // 2
        return bx, by, cell

    def _draw_board(self, surface, state=None):
        bx, by, cell = self._compute_board_geometry()
        
        # Datos del estado actual o del replay
        p_pos = state['player_pos'] if state else self.player_pos
        d_positions = state['dragons'] if state else [d.pos for d in self.dragons]
        keys = state['keys_remaining'] if state else self.keys_positions
        k_coll = state.get('keys_collected', 0) if state else self.keys_collected

        # Dibujar Grilla
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(bx + c * cell, by + r * cell, cell, cell)
                self._draw_tile(surface, rect, self.grid_map[r][c] == 1)
                if [r, c] == self.door_position:
                    color = C_DOOR_OPEN if k_coll == REQUIRED_KEYS else C_DOOR_LOCKED
                    pygame.draw.rect(surface, color, rect.inflate(-8, -8), border_radius=8)

        for k in keys:
            rect = pygame.Rect(bx + k[1] * cell, by + k[0] * cell, cell, cell).inflate(-cell*0.4, -cell*0.4)
            pygame.draw.polygon(surface, C_KEY, [(rect.centerx, rect.top), (rect.left, rect.centery), (rect.centerx, rect.bottom), (rect.right, rect.centery)])

        self._draw_player(surface, pygame.Rect(bx + p_pos[1] * cell, by + p_pos[0] * cell, cell, cell))

        for i, pos in enumerate(d_positions):
            d_type = self.dragons[i].type if i < len(self.dragons) else 'A'
            rect = pygame.Rect(bx + pos[1] * cell, by + pos[0] * cell, cell, cell)
            img = self.dragon_images.get(d_type)
            if img:
                img_scaled = pygame.transform.smoothscale(img, (cell, cell))
                surface.blit(img_scaled, rect.topleft)

    def _draw_tile(self, surface, rect, is_wall):
        if is_wall:
            draw_shadowed_round_rect(surface, rect, C_WALL, radius=8)
        else:
            pygame.draw.rect(surface, C_FLOOR, rect, border_radius=8)
            pygame.draw.rect(surface, C_FLOOR_GRID, rect, 1, border_radius=8)

    def _draw_player(self, surface, rect):
        size = int(rect.w * 0.8)
        img = pygame.transform.smoothscale(self.player_img, (size, size))
        surface.blit(img, (rect.centerx - size//2, rect.centery - size//2))

    def _draw_panel(self, surface):
        
        panel_rect = pygame.Rect(WINDOW_W - PANEL_W - MARGIN, MARGIN, PANEL_W, WINDOW_H - (MARGIN * 2))
    
     
        from ui import draw_panel, draw_controls_list
    
        level_title = f"Nivel: {self.level_file.replace('.json', '').replace('_', ' ').upper()}"
        draw_panel(surface, panel_rect, level_title, self.app.font_big, self.app.font)

       
        y_offset = panel_rect.y + 80
        keys_text = self.app.font_big.render(f"Llaves: {self.keys_collected} / {REQUIRED_KEYS}", True, (0, 255, 100))
        surface.blit(keys_text, (panel_rect.x + 30, y_offset))

       
        controls_y = y_offset + 100 
        draw_controls_list(
            surface, 
            panel_rect.x + 30, 
            controls_y, 
            self.app.font_big, 
            self.app.font
    )

    def draw(self, surface):
        surface.fill(C_BG)
       
        state = self._get_history_list()[self.replay_idx] if self.in_replay else None
        self._draw_board(surface, state)
        self._draw_panel(surface)

       
        if self.in_replay:
            h_list = self._get_history_list()
            txt = self.app.font_big.render(f"FRAME: {self.replay_idx + 1} / {len(h_list)}", True, (255, 255, 255))
            rect = txt.get_rect(center=((WINDOW_W - PANEL_W)//2, WINDOW_H - 50))
            pygame.draw.rect(surface, (0,0,0,180), rect.inflate(20,10), border_radius=5)
            surface.blit(txt, rect)

        if self.game_over and not self.in_replay: 
            self._draw_overlay(surface)
        if time.time() < self.toast_until:
            from ui import draw_hint 
            txt = self.app.font.render(self.toast, True, (255, 255, 0))
            rect = txt.get_rect(center=(WINDOW_W // 2, WINDOW_H - 100))
            surface.blit(txt, rect)

    def _draw_overlay(self, surface):
        overlay = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180)) # Fondo semi-transparente
        surface.blit(overlay, (0, 0))

        
        if self.victory:
            msg = "¡VICTORIA MÍSTICA!"
            color = (0, 255, 100) # Verde
        else:
            msg = "HAS CAÍDO EN EL CALABOZO"
            color = (255, 50, 50) # Rojo

        
        title = self.app.font_huge.render(msg, True, color)
        surface.blit(title, (WINDOW_W//2 - title.get_width()//2, WINDOW_H//2 - 100))

        opciones = [
            "Presiona 'R' para ver la Repetición (Replay)",
            "Presiona 'N' para Reiniciar Nivel",
            "Presiona 'ESC' para volver al Menú"
        ]

        curr_y = WINDOW_H // 2 + 20
        for texto in opciones:
            txt_surf = self.app.font_big.render(texto, True, (255, 255, 255))
            surface.blit(txt_surf, (WINDOW_W//2 - txt_surf.get_width()//2, curr_y))
            curr_y += 45 # Espaciado entre líneas

    def export_replay(self):
        save_replay(self.history, self.replay_path)
        self._toast("Replay guardado")

    def load_replay(self):
        if os.path.exists(self.replay_path):
            self.history = load_replay_file(self.replay_path)
            self._history_list = None
            self.start_replay()
            self._toast("Replay cargado")

    def _toast(self, msg: str, seconds: float = 4.0):
        self.toast, self.toast_until = msg, time.time() + seconds