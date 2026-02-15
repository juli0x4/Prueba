# replay.py
# Implementación educativa de ReplayLog usando lista enlazada (y adaptadores para JSON/listas).
# También incluye una pila simple (UndoStack) para demostrar estructuras de datos.

import json
from typing import Any, Dict, List, Optional

class ReplayNode:
    def __init__(self, turn_data: Dict[str, Any]):
        self.turn = turn_data
        self.next: Optional["ReplayNode"] = None

class ReplayLog:
    """
    Lista enlazada simple para almacenar turns. Proporciona append O(1) con tail.
    Se puede convertir a una lista para guardar a JSON.
    """
    def __init__(self):
        self.head: Optional[ReplayNode] = None
        self.tail: Optional[ReplayNode] = None
        self.length: int = 0

    def append(self, turn_data: Dict[str, Any]) -> None:
        node = ReplayNode(turn_data)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.length += 1

    def to_list(self) -> List[Dict[str, Any]]:
        out = []
        cur = self.head
        while cur is not None:
            out.append(cur.turn)
            cur = cur.next
        return out

    @classmethod
    def from_list(cls, data: List[Dict[str, Any]]) -> "ReplayLog":
        rl = cls()
        for d in data:
            rl.append(d)
        return rl

def record_turn(replay: Any, turn_number: int, player_pos, dragons: Dict[str, List[int]], player_dir: Optional[str] = None, keys_remaining: Optional[List[List[int]]] = None) -> None:
    """
    Crea la estructura de turno y la añade al replay.
    'replay' puede ser un ReplayLog o una lista.
    """
    turn = {
        "turn": turn_number,
        "player_pos": list(player_pos) if isinstance(player_pos, (tuple, list)) else player_pos,
        "player_dir": player_dir,
        "dragons": {k: list(v) for k, v in dragons.items()},
        "keys_remaining": [list(k) for k in keys_remaining] if keys_remaining is not None else []
    }
    if isinstance(replay, ReplayLog):
        replay.append(turn)
    elif isinstance(replay, list):
        replay.append(turn)
    else:
        raise TypeError("replay must be a ReplayLog or a list")

def save_replay(replay: Any, filename: str = "replay.json") -> None:
    """
    Guarda replay en JSON. Acepta ReplayLog o lista de turns.
    """
    if isinstance(replay, ReplayLog):
        data = replay.to_list()
    elif isinstance(replay, list):
        data = replay
    else:
        raise TypeError("replay must be a ReplayLog or a list")
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_replay(filename: str = "replay.json") -> ReplayLog:
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)
    return ReplayLog.from_list(data)

# Estructura de datos adicional: pila para 'undo' de estados
class UndoStack:
    """Implementación simple de pila (LIFO) usando lista interna."""
    def __init__(self):
        self._stack: List[Dict[str, Any]] = []

    def push(self, state: Dict[str, Any]) -> None:
        self._stack.append(state)

    def pop(self) -> Optional[Dict[str, Any]]:
        if not self._stack:
            return None
        return self._stack.pop()

    def peek(self) -> Optional[Dict[str, Any]]:
        if not self._stack:
            return None
        return self._stack[-1]
    def record_state(self):
        state = {
            "turn": self.turn_counter,
            "player_pos": list(self.player_pos),
            "dragons": {str(i): list(d.pos) for i, d in enumerate(self.dragons)},
            "keys_remaining": [list(k) for k in self.keys_positions],
            "keys_collected": self.keys_collected,
            "game_over": self.game_over,
            "victory": self.victory
        }
        self.history.append(state) # Usa el append de ReplayLog (LinkedList)
        self.turn_counter += 1
        self._history_list = None
# Generador para reproducir el replay paso a paso
def replay_iterator(replay: ReplayLog):
    cur = replay.head
    while cur is not None:
        yield cur.turn
        cur = cur.next

# Prueba rápida
if __name__ == "__main__":
    rl = ReplayLog()
    record_turn(rl, 1, (2,3), {"A":(5,1),"B":(7,4),"C":(3,6)}, player_dir="RIGHT", keys_remaining=[(1,1),(4,5)])
    record_turn(rl, 2, (2,4), {"A":(4,1),"B":(6,4),"C":(3,5)}, player_dir="RIGHT", keys_remaining=[(4,5)])
    save_replay(rl, "example_replay.json")

    loaded = load_replay("example_replay.json")
    print("Replay length:", loaded.length)
    for turn in replay_iterator(loaded):
        print(turn)