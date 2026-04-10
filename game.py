import pygame
import sys
import random
import pickle
import os
from settings import current_settings
from constants import *

# Константы
TILE_SIZE = 40
GRAVITY = 0.8
JUMP_STRENGTH = -15
PLAYER_SPEED = 5
WORLD_WIDTH_TILES = 200
WORLD_HEIGHT_TILES = 60
MAX_STACK = 64
MAX_HEALTH = 20
INVULNERABLE_TIME = 60  # кадров неуязвимости после урона

SAVE_FILE = "world_save.dat"

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE * 2)
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.health = MAX_HEALTH
        self.invulnerable = 0  # счётчик кадров неуязвимости
        self.spawn_x = x
        self.spawn_y = y

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def take_damage(self, amount):
        if self.invulnerable <= 0 and amount > 0:
            self.health -= amount
            self.invulnerable = INVULNERABLE_TIME
            if self.health < 0:
                self.health = 0

    def update(self, tiles):
        # Гравитация
        self.vel_y += GRAVITY
        self.move(0, self.vel_y)
        self.on_ground = False

        # Коллизия по вертикали
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                if self.vel_y > 0:  # падение
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                    # Урон от падения (если скорость была большой)
                    if self.vel_y > 15:
                        damage = int((self.vel_y - 15) // 2)
                        self.take_damage(damage)
                elif self.vel_y < 0:  # прыжок
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0

        # Горизонтальное движение
        self.move(self.vel_x, 0)
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                self.vel_x = 0

        # Таймер неуязвимости
        if self.invulnerable > 0:
            self.invulnerable -= 1

    def is_dead(self):
        return self.health <= 0

    def respawn(self):
        self.health = MAX_HEALTH
        self.rect.x = self.spawn_x
        self.rect.y = self.spawn_y
        self.vel_x = self.vel_y = 0
        self.invulnerable = INVULNERABLE_TIME

class Tile:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.color = color

    def type_name(self):
        return COLOR_TO_TYPE.get(self.color, "unknown")

class Inventory:
    def __init__(self):
        # Каждый слот: {"type": str, "count": int} или None
        self.slots = [None] * 9
        self.selected = 0

    def add_item(self, block_type, count=1):
        """Добавляет предметы в инвентарь, учитывая стаки до MAX_STACK."""
        # Сначала пытаемся добавить в существующий слот с таким же типом
        for slot in self.slots:
            if slot and slot["type"] == block_type and slot["count"] < MAX_STACK:
                space = MAX_STACK - slot["count"]
                add = min(space, count)
                slot["count"] += add
                count -= add
                if count == 0:
                    return True
        # Ищем пустой слот для остатка
        for i, slot in enumerate(self.slots):
            if slot is None:
                add = min(MAX_STACK, count)
                self.slots[i] = {"type": block_type, "count": add}
                count -= add
                if count == 0:
                    return True
        return False  # инвентарь полон

    def get_selected_block(self):
        slot = self.slots[self.selected]
        return slot["type"] if slot else None

    def use_selected(self, count=1):
        """Уменьшает количество предметов в выбранном слоте."""
        slot = self.slots[self.selected]
        if slot:
            slot["count"] -= count
            if slot["count"] <= 0:
                self.slots[self.selected] = None

def generate_world():
    tiles = []
    ground_base = WORLD_HEIGHT_TILES - 15
    height_map = []
    height = ground_base

    for x in range(WORLD_WIDTH_TILES):
        height += random.choice([-1, 0, 1, 1])
        height = max(10, min(height, WORLD_HEIGHT_TILES - 10))
        height_map.append(height)

    for x in range(WORLD_WIDTH_TILES):
        ground_y = height_map[x]
        tiles.append(Tile(x, ground_y, GRASS_COLOR))
        for y in range(ground_y + 1, ground_y + 4):
            tiles.append(Tile(x, y, DIRT_COLOR))
        for y in range(ground_y + 4, WORLD_HEIGHT_TILES):
            tiles.append(Tile(x, y, STONE_COLOR))

    # Деревья
    for x in range(5, WORLD_WIDTH_TILES - 5, 8):
        if random.random() < 0.4:
            ground_y = height_map[x]
            tree_height = random.randint(4, 6)
            for y in range(ground_y - tree_height, ground_y):
                tiles.append(Tile(x, y, WOOD_COLOR))
            leaf_start = ground_y - tree_height
            for ly in range(leaf_start - 2, leaf_start + 1):
                for lx in range(x - 2, x + 3):
                    if abs(lx - x) <= 2 and abs(ly - leaf_start) <= 1:
                        if not (lx == x and ly >= leaf_start - 1 and ly < ground_y):
                            tiles.append(Tile(lx, ly, LEAVES_COLOR))
            for lx in range(x - 1, x + 2):
                tiles.append(Tile(lx, leaf_start - 2, LEAVES_COLOR))

    return tiles, height_map

def save_world(tiles, player, inventory):
    data = {
        "tiles": [(t.rect.x // TILE_SIZE, t.rect.y // TILE_SIZE, t.color) for t in tiles],
        "player": (player.rect.x, player.rect.y, player.health, player.spawn_x, player.spawn_y),
        "inventory": [(slot["type"], slot["count"]) if slot else None for slot in inventory.slots],
        "selected": inventory.selected
    }
    with open(SAVE_FILE, 'wb') as f:
        pickle.dump(data, f)
    print("Мир сохранён.")

def load_world():
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, 'rb') as f:
            data = pickle.load(f)
        tiles = [Tile(tx, ty, color) for tx, ty, color in data["tiles"]]
        px, py, phealth, spawn_x, spawn_y = data["player"]
        player = Player(px, py)
        player.health = phealth
        player.spawn_x = spawn_x
        player.spawn_y = spawn_y
        inventory = Inventory()
        for i, slot_data in enumerate(data["inventory"]):
            if slot_data:
                inventory.slots[i] = {"type": slot_data[0], "count": slot_data[1]}
        inventory.selected = data["selected"]
        return tiles, player, inventory
    except Exception as e:
        print(f"Ошибка загрузки: {e}")
        return None

def draw_health(screen, player, x, y):
    heart_size = 30
    for i in range(MAX_HEALTH // 2):  # 10 сердец
        heart_x = x + i * (heart_size + 5)
        if player.health >= (i + 1) * 2:
            # Полное сердце
            pygame.draw.rect(screen, (255, 0, 0), (heart_x, y, heart_size, heart_size))
        elif player.health >= i * 2 + 1:
            # Половинчатое сердце
            pygame.draw.rect(screen, (255, 0, 0), (heart_x, y, heart_size // 2, heart_size))
        else:
            # Пустое сердце
            pygame.draw.rect(screen, (100, 0, 0), (heart_x, y, heart_size, heart_size), 2)

def game_loop(screen):
    clock = pygame.time.Clock()
    WIDTH, HEIGHT = screen.get_size()

    global WORLD_WIDTH_TILES, WORLD_HEIGHT_TILES
    WORLD_WIDTH_TILES = current_settings.get("world_width", 200)
    WORLD_HEIGHT_TILES = current_settings.get("world_height", 60)

    loaded = load_world()
    if loaded:
        tiles, player, inventory = loaded
        print("Мир загружен.")
    else:
        tiles, height_map = generate_world()
        spawn_x = 5 * TILE_SIZE
        spawn_y = 0
        for tile in tiles:
            if tile.rect.x == spawn_x and tile.rect.y < spawn_y:
                spawn_y = tile.rect.y
        player = Player(spawn_x, spawn_y - TILE_SIZE * 2)
        player.spawn_x = spawn_x
        player.spawn_y = spawn_y - TILE_SIZE * 2
        inventory = Inventory()
        # Стартовые предметы (стаки)
        inventory.add_item("wood", 10)
        inventory.add_item("dirt", 64)
        inventory.add_item("grass", 32)

    camera_x = camera_y = 0
    running = True
    font = pygame.font.Font(None, 24)

    while running:
        # Если игрок мёртв, обрабатываем возрождение
        if player.is_dead():
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:  # нажми R для возрождения
                player.respawn()
            # Отображение экрана смерти
            screen.fill((0, 0, 0))
            death_surf = font.render("Вы погибли! Нажмите R для возрождения", True, WHITE)
            death_rect = death_surf.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(death_surf, death_rect)
            pygame.display.flip()
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    save_world(tiles, player, inventory)
                    running = False
            continue

        mouse_pos = pygame.mouse.get_pos()
        world_mouse_x = mouse_pos[0] + camera_x
        world_mouse_y = mouse_pos[1] + camera_y
        mouse_tile_x = world_mouse_x // TILE_SIZE
        mouse_tile_y = world_mouse_y // TILE_SIZE

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    save_world(tiles, player, inventory)
                    running = False
                if event.key == pygame.K_SPACE and player.on_ground and not player.is_dead():
                    player.vel_y = JUMP_STRENGTH
                if pygame.K_1 <= event.key <= pygame.K_9:
                    inventory.selected = event.key - pygame.K_1
                if event.key == pygame.K_F5:
                    save_world(tiles, player, inventory)

            if event.type == pygame.MOUSEBUTTONDOWN and not player.is_dead():
                if event.button == 1:  # ЛКМ — ломать
                    dist = ((mouse_tile_x * TILE_SIZE - player.rect.centerx)**2 +
                            (mouse_tile_y * TILE_SIZE - player.rect.centery)**2)**0.5
                    if dist <= 5 * TILE_SIZE:
                        for tile in tiles[:]:
                            if tile.rect.collidepoint(world_mouse_x, world_mouse_y):
                                block_type = tile.type_name()
                                inventory.add_item(block_type, 1)
                                tiles.remove(tile)
                                break
                elif event.button == 3:  # ПКМ — ставить
                    selected = inventory.get_selected_block()
                    if selected:
                        occupied = any(t.rect.collidepoint(world_mouse_x, world_mouse_y) for t in tiles)
                        if not occupied:
                            dist = ((mouse_tile_x * TILE_SIZE - player.rect.centerx)**2 +
                                    (mouse_tile_y * TILE_SIZE - player.rect.centery)**2)**0.5
                            if dist <= 5 * TILE_SIZE:
                                tiles.append(Tile(mouse_tile_x, mouse_tile_y, BLOCK_TYPES[selected]))
                                inventory.use_selected(1)

        if not player.is_dead():
            keys = pygame.key.get_pressed()
            player.vel_x = 0
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                player.vel_x = -PLAYER_SPEED
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                player.vel_x = PLAYER_SPEED

            player.update(tiles)

        # Камера
        camera_x = max(0, min(player.rect.centerx - WIDTH // 2,
                              WORLD_WIDTH_TILES * TILE_SIZE - WIDTH))
        camera_y = max(0, min(player.rect.centery - HEIGHT // 2,
                              WORLD_HEIGHT_TILES * TILE_SIZE - HEIGHT))

        # Отрисовка
        screen.fill(SKY_COLOR)

        for tile in tiles:
            screen_rect = pygame.Rect(tile.rect.x - camera_x, tile.rect.y - camera_y,
                                      TILE_SIZE, TILE_SIZE)
            if -TILE_SIZE <= screen_rect.x <= WIDTH and -TILE_SIZE <= screen_rect.y <= HEIGHT:
                pygame.draw.rect(screen, tile.color, screen_rect)

        if not player.is_dead():
            player_rect = pygame.Rect(player.rect.x - camera_x, player.rect.y - camera_y,
                                      player.rect.width, player.rect.height)
            # Мерцание при неуязвимости
            if player.invulnerable <= 0 or (player.invulnerable // 5) % 2 == 0:
                pygame.draw.rect(screen, PLAYER_COLOR, player_rect)

            # Ник
            name_surf = font.render(current_settings.get("player_name", "Player"), True, WHITE)
            name_rect = name_surf.get_rect(center=(player_rect.centerx, player_rect.top - 15))
            screen.blit(name_surf, name_rect)

        # Подсветка блока
        if not player.is_dead():
            dist_to_cursor = ((mouse_tile_x * TILE_SIZE - player.rect.centerx)**2 +
                              (mouse_tile_y * TILE_SIZE - player.rect.centery)**2)**0.5
            if dist_to_cursor <= 5 * TILE_SIZE:
                hl_rect = pygame.Rect(mouse_tile_x * TILE_SIZE - camera_x,
                                      mouse_tile_y * TILE_SIZE - camera_y,
                                      TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(screen, WHITE, hl_rect, 2)

        # Здоровье
        draw_health(screen, player, 10, 10)

        # Инвентарь
        slot_size = 50
        start_x = (WIDTH - (slot_size * 9 + 8 * 5)) // 2
        y = HEIGHT - slot_size - 10
        for i in range(9):
            rect = pygame.Rect(start_x + i * (slot_size + 5), y, slot_size, slot_size)
            color = INVENTORY_SELECTED if i == inventory.selected else INVENTORY_SLOT
            pygame.draw.rect(screen, color, rect, border_radius=5)
            slot = inventory.slots[i]
            if slot:
                inner = rect.inflate(-10, -10)
                pygame.draw.rect(screen, BLOCK_TYPES[slot["type"]], inner)
                count_surf = font.render(str(slot["count"]), True, WHITE)
                screen.blit(count_surf, (rect.x + 2, rect.y + 2))
            num_surf = font.render(str(i+1), True, WHITE)
            screen.blit(num_surf, (rect.x + 3, rect.y + 3))

        pygame.display.flip()
        clock.tick(60)
