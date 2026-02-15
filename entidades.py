import collections
import random
from config import DIRECTIONS

class Pathfinder:
    @staticmethod
    def get_next_step(start, target, grid_map, rows, cols, occupied_cells=None):
        start, target = tuple(start), tuple(target)
        if start == target:
            return start

        # Si el objetivo es pared, no intentar buscar
        if grid_map[target[0]][target[1]] == 1:
            return start

        queue = collections.deque([start])
        visited = {start} 
        parent = {start: None}

        while queue:
            current = queue.popleft()
            if current == target:
                break

            r, c = current
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                # Validamos límites del mapa y paredes reales (1)
                if (0 <= nr < rows and 0 <= nc < cols and
                    grid_map[nr][nc] != 1 and (nr, nc) not in visited):
                    visited.add((nr, nc))
                    parent[(nr, nc)] = current
                    queue.append((nr, nc))

        if target not in parent:
            return start

        node = target
        while parent[node] != start:
            node = parent[node]
        return node

class Dragon:
    
    def __init__(self, pos, d_type): 
        self.pos = list(pos)
        self.type = d_type 

    def get_target(self, state):
        
        raise NotImplementedError

    def update(self, state):
        target = self.get_target(state)
        
        next_step = Pathfinder.get_next_step(
            start=tuple(self.pos),
            target=target,
            grid_map=state["grid"],
            rows=state["rows"],
            cols=state["cols"],
            occupied_cells=state["occupied"]
        )
        self.pos = list(next_step)



class DragonA(Dragon):
    """Sombra: Persecución directa (Target = Posición actual del jugador)."""
    def get_target(self, state):
        return tuple(state["player_pos"])

class DragonB(Dragon):
    """Interceptor: Predice la posición del jugador basándose en su dirección."""
    def get_target(self, state):
        pr, pc = state["player_pos"]
        dr, dc = state["player_dir"]
        steps = 4
        
        tr = max(0, min(pr + dr * steps, state["rows"] - 1))
        tc = max(0, min(pc + dc * steps, state["cols"] - 1))
        
        # Si el punto futuro es pared, perseguir al jugador directamente
        if state["grid"][tr][tc] == 1:
            return (pr, pc)
        return (tr, tc)

class DragonC(Dragon):
    """Estratégico: Alterna entre interceptar y perseguir según Distancia de Manhattan."""
    def get_target(self, state):
        pr, pc = state["player_pos"]
        r, c = self.pos
        
        dist = abs(r - pr) + abs(c - pc)
        
        # Si está lejos (más de 6 celdas), intenta flanquear/interceptar
        if dist > 6:
            dr, dc = state["player_dir"]
            # Intenta adelantarse 3 celdas en lugar de 2 para ser más agresivo
            tr = max(0, min(pr + dr * 3, state["rows"] - 1))
            tc = max(0, min(pc + dc * 3, state["cols"] - 1))
            
            if state["grid"][tr][tc] == 0:
                return (tr, tc)
        
        # Si está cerca, cambia a persecución pura para asegurar la captura
        return (pr, pc)