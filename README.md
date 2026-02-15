Calabozo Místico (Courier-Style)
Juego en Python + Pygame tipo laberinto (grid) con una interfaz estilo Courier-Quest.

Requisitos
Python 3.10+
Pygame
Instalar dependencias:

pip install -r requirements.txt
Ejecutar
python main.py
Controles
WASD / Flechas: mover jugador
F5: guardar partida en saves/savegame.json
F9: cargar partida desde saves/savegame.json
F6: exportar replay a saves/replay.json
F10: cargar replay desde saves/replay.json
ESC: volver al menú
Al finalizar (victoria o derrota):

R: ver replay
N: reiniciar
Reglas
Debes recoger 4 llaves para abrir la puerta.
Si un dragón llega a tu casilla → Game Over.
Créditos de integración
Motor visual: inspirado en el estilo del proyecto Courier-Quest (paneles, colores, UI).
Guardado/Carga: integrado desde save_load.py.
Estructuras Utilizadas
replay.py: Lista Enlazada Simple para almacenar el historial de turnos de la partida Se usa ReplayNode como nodo que almacena los datos de un turno, y usa un puntero al siguiente, y ReplayLog es propiamente la lista enlazada con punteros al head (inicio) y al tail (final), permitiendo realizar inserciones en O(1), mientras que se tiene O(n) para poder guardar y cargar la repetición, dependiendo de la cantidad de turnos.

save_load.py: Se utiliza recursión en el método de convertir tuplas a listas. Esto se hace esta para poder guardar correctamente en JSON, y se aplica la recursión simplificar y abarcar los diferentes escenarios, donde puede haber tuplas solas, anidadas o en lista, este proceso está diseñado para cumplir una complejidad de O(n), sin embargo dentro del juego sin importar nada, se mantiene un tamaño similar de datos (solo puede variar la ubicación de llaves según su cantidad), así que en ese caso funcionaría como O(1), al igual que el guardado y la carga.

entidades.py : Se implementa una jerarquía de clases con un método polimórfico get_target que define el comportamiento táctico de cada enemigo. DragonA (Sombra): Utiliza un algoritmo de persecución directa con una complejidad de O(1) para la obtención del objetivo, devolviendo simplemente la posición actual del jugador. DragonB (Interceptor): Implementa un algoritmo de predicción de trayectoria que calcula un punto futuro proyectando la dirección del jugador (player_dir) en 4 unidades. Incluye una validación de colisiones con el mapa (grid) para degradar a persecución simple si el punto proyectado es un obstáculo, asegurando que el objetivo siempre sea una celda navegable. DragonC (Estratégico): Utiliza un algoritmo de comportamiento híbrido basado en la Distancia de Manhattan (d = |r1 - r2| + |c1 - c2|). Si la distancia es mayor a 6 celdas, aplica una lógica de flanqueo prediciendo 3 unidades de movimiento; al reducirse la distancia, el algoritmo conmuta automáticamente a persecución directa. Esta toma de decisiones ocurre en tiempo real con una complejidad de O(1), optimizando la agresividad de la entidad según la proximidad del objetivo.
