# Calabozo Místico - Courier Style

# Window
WINDOW_W = 1500
WINDOW_H = 900
FPS = 60

# Layout
PANEL_W = 520      # right side panel width (Courier-like)
MARGIN = 24
TOP_BAR_H = 72
BOTTOM_BAR_H = 24

# Gameplay
REQUIRED_KEYS = 4
DRAGON_MOVE_INTERVAL = 0.45  # seconds
REPLAY_STEP_INTERVAL = 0.18

# Colors (Courier-like dark theme)
C_BG = (18, 20, 24)
C_PANEL = (20, 24, 28)
C_PANEL_BORDER = (80, 90, 100)
C_TEXT = (235, 235, 235)
C_TEXT_DIM = (190, 190, 190)

# Tiles
C_FLOOR = (56, 60, 66)
C_FLOOR_GRID = (35, 38, 44)
C_WALL = (140, 100, 70)
C_WALL_DARK = (110, 78, 54)

C_DOOR_LOCKED = (40, 90, 170)
C_DOOR_OPEN = (70, 180, 120)

C_KEY = (240, 210, 80)

# ---- Compatibilidad para direcciones ----
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

# ==========================================================
# SECCIÓN DE DRAGONES (Sprites y Colores)
# ==========================================================

# 1. Rutas de las imágenes (dentro de la carpeta assets)
DRAGON_A_IMG = "assets/DragonA.png"
DRAGON_B_IMG = "assets/DragonB.png"
DRAGON_C_IMG = "assets/DragonC.png"

# 2. Variables de color que busca 'game.py' (C_DRAGON_...)
C_DRAGON_A = (235, 90, 90)
C_DRAGON_B = (235, 150, 100)
C_DRAGON_C = (200, 80, 130)

# 3. Variables de color que busca 'entidades.py' (COLOR_DRAGON_...)
COLOR_DRAGON_A = C_DRAGON_A
COLOR_DRAGON_B = C_DRAGON_B
COLOR_DRAGON_C = C_DRAGON_C