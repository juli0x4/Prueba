# Funciones para guardar y cargar el estado del juego (JSON-friendly).

import json
from typing import Any
import os 

def _convert_tuples_to_lists(obj: Any):
    # Recorre estructura y convierte tuplas a listas, para JSON
    if isinstance(obj, tuple):
        return [_convert_tuples_to_lists(x) for x in obj]
    if isinstance(obj, list):
        return [_convert_tuples_to_lists(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _convert_tuples_to_lists(v) for k, v in obj.items()}
    return obj

def save_game(data, path):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True # Indica éxito
    except Exception as e:
        print(f"Error al guardar: {e}")
        return False # Indica fallo

def load_game(path):
    try:
        if not os.path.exists(path): return None
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error al cargar: {e}")
        return None

    # Conversión básica y segura para claves esperadas:
    def _maybe_tuple(pos):
        if isinstance(pos, list) and len(pos) == 2 and all(isinstance(x, int) for x in pos):
            return tuple(pos)
        return pos

    if "player" in state and isinstance(state["player"], dict) and "pos" in state["player"]:
        state["player"]["pos"] = _maybe_tuple(state["player"]["pos"])
    if "dragons" in state and isinstance(state["dragons"], dict):
        for k, v in list(state["dragons"].items()):
            state["dragons"][k] = _maybe_tuple(v)
    if "keys_remaining" in state and isinstance(state["keys_remaining"], list):
        state["keys_remaining"] = [_maybe_tuple(p) for p in state["keys_remaining"]]
    if "door" in state and isinstance(state["door"], dict) and "pos" in state["door"]:
        state["door"]["pos"] = _maybe_tuple(state["door"]["pos"])

    return state


# Prueba rápida
if __name__ == "__main__":
    example = {
        "level_id": 1,
        "version": "v1",
        "turn": 0,
        "player": {"pos": (2, 3), "dir": "RIGHT"},
        "dragons": {"A": (5, 1), "B": (7, 4), "C": (3, 6)},
        "keys_collected": 1,
        "keys_remaining": [(1,1), (4,5)],
        "door": {"pos": (9,9), "open": False}
    }
    save_game(example, "example_save.json")
    loaded = load_game("example_save.json", convert_positions_to_tuples=True)
    print("Cargado:", loaded)