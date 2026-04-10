# Цвета
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
BLACK = (0, 0, 0)

# Цвета мира
SKY_COLOR = (135, 206, 235)
GRASS_COLOR = (34, 139, 34)
DIRT_COLOR = (101, 67, 33)
STONE_COLOR = (128, 128, 128)
WOOD_COLOR = (139, 69, 19)
LEAVES_COLOR = (0, 100, 0)
PLAYER_COLOR = (255, 0, 0)

INVENTORY_BG = (50, 50, 50)
INVENTORY_SLOT = (100, 100, 100)
INVENTORY_SELECTED = (200, 200, 0)

# Типы блоков
BLOCK_TYPES = {
    "grass": GRASS_COLOR,
    "dirt": DIRT_COLOR,
    "stone": STONE_COLOR,
    "wood": WOOD_COLOR,
    "leaves": LEAVES_COLOR,
}
COLOR_TO_TYPE = {v: k for k, v in BLOCK_TYPES.items()}
