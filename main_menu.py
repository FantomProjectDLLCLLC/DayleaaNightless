import pygame
import sys
import game
import settings
from settings import current_settings, save_settings
from constants import *

class Button:
    def __init__(self, text, x, y, width, height, action=None, font=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action = action
        self.font = font if font else pygame.font.Font(None, 60)
        self.color = GRAY
        self.hover_color = LIGHT_GRAY
        self.current_color = self.color

    def draw(self, surface):
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=10)
        text_surf = self.font.render(self.text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def update(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.current_color = self.hover_color
        else:
            self.current_color = self.color

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.action:
                self.action()
                return True
        return False

class InputBox:
    def __init__(self, x, y, w, h, text='', font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = GRAY
        self.text = text
        self.font = font if font else pygame.font.Font(None, 40)
        self.txt_surface = self.font.render(text, True, BLACK)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
                self.color = LIGHT_GRAY
            else:
                self.active = False
                self.color = GRAY
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
                self.color = GRAY
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if len(self.text) < 20:
                    self.text += event.unicode
            self.txt_surface = self.font.render(self.text, True, BLACK)

    def update(self):
        pass

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + 5))

def quit_action():
    pygame.quit()
    sys.exit()

def options_menu(screen):
    """Экран настроек."""
    WIDTH, HEIGHT = screen.get_size()
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 50)
    small_font = pygame.font.Font(None, 36)

    # Копия текущих настроек для редактирования
    settings_data = current_settings.copy()

    # Функция обновления значений на экране
    def get_value_surfaces():
        return {
            'width': small_font.render(str(settings_data["world_width"]), True, WHITE),
            'height': small_font.render(str(settings_data["world_height"]), True, WHITE),
            'character': small_font.render(settings_data["character"], True, WHITE)
        }

    values = get_value_surfaces()

    # --- Функции изменения настроек ---
    def increase_width():
        if settings_data["world_width"] < 500:
            settings_data["world_width"] += 10
            nonlocal values
            values = get_value_surfaces()

    def decrease_width():
        if settings_data["world_width"] > 50:
            settings_data["world_width"] -= 10
            nonlocal values
            values = get_value_surfaces()

    def increase_height():
        if settings_data["world_height"] < 100:
            settings_data["world_height"] += 5
            nonlocal values
            values = get_value_surfaces()

    def decrease_height():
        if settings_data["world_height"] > 15:
            settings_data["world_height"] -= 5
            nonlocal values
            values = get_value_surfaces()

    def change_character():
        settings_data["character"] = "alt" if settings_data["character"] == "default" else "default"
        nonlocal values
        values = get_value_surfaces()

    # --- Координаты (центрирование) ---
    center_x = WIDTH // 2
    start_y = HEIGHT // 2 - 120
    line_spacing = 80

    btn_w, btn_h = 60, 50
    input_w, input_h = 250, 45

    # Кнопки +/- для ширины
    width_up_btn = Button("+", center_x + 150, start_y - 10, btn_w, btn_h, increase_width, small_font)
    width_down_btn = Button("-", center_x + 220, start_y - 10, btn_w, btn_h, decrease_width, small_font)

    # Кнопки +/- для высоты
    height_up_btn = Button("+", center_x + 150, start_y + line_spacing - 10, btn_w, btn_h, increase_height, small_font)
    height_down_btn = Button("-", center_x + 220, start_y + line_spacing - 10, btn_w, btn_h, decrease_height, small_font)

    # Кнопка смены персонажа
    char_btn = Button("Сменить", center_x + 150, start_y + line_spacing*2 - 10, 140, btn_h, change_character, small_font)

    # Поле ввода ника
    name_input = InputBox(center_x + 150, start_y + line_spacing*3 - 5, input_w, input_h,
                          text=settings_data["player_name"], font=small_font)

    # Кнопки "Сохранить" и "Назад"
    save_btn = Button("Сохранить", center_x - 160, HEIGHT - 120, 150, 60, None, font)
    back_btn = Button("Назад", center_x + 10, HEIGHT - 120, 150, 60, None, font)

    # --- Действия кнопок ---
    def save_and_exit():
        settings_data["player_name"] = name_input.text
        for key in settings_data:
            current_settings[key] = settings_data[key]
        save_settings(current_settings)
        return True

    def go_back():
        return True

    save_btn.action = lambda: save_and_exit()
    back_btn.action = lambda: go_back()

    # --- Главный цикл меню настроек ---
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            name_input.handle_event(event)

            # Обработка нажатий кнопок
            result = None
            for btn in [width_up_btn, width_down_btn, height_up_btn, height_down_btn,
                        char_btn, save_btn, back_btn]:
                if btn.handle_event(event):
                    result = btn.action() if btn.action else None

            if result is True:
                running = False

        # Обновление подсветки кнопок
        for btn in [width_up_btn, width_down_btn, height_up_btn, height_down_btn,
                    char_btn, save_btn, back_btn]:
            btn.update(mouse_pos)
        name_input.update()

        # --- Отрисовка ---
        screen.fill(BLACK)

        # Заголовок
        title_surf = font.render("Настройки", True, WHITE)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 80))
        screen.blit(title_surf, title_rect)

        # Метки и значения
        labels = [
            ("Ширина мира:", center_x - 200, start_y),
            (str(settings_data["world_width"]), center_x + 50, start_y),
            ("Высота мира:", center_x - 200, start_y + line_spacing),
            (str(settings_data["world_height"]), center_x + 50, start_y + line_spacing),
            ("Персонаж:", center_x - 200, start_y + line_spacing * 2),
            (settings_data["character"], center_x + 50, start_y + line_spacing * 2),
            ("Никнейм:", center_x - 200, start_y + line_spacing * 3),
        ]

        for i, (text, x, y) in enumerate(labels):
            if i % 2 == 0:   # чётные — названия полей (крупный шрифт)
                surf = font.render(text, True, WHITE)
            else:            # нечётные — значения (мелкий шрифт)
                surf = small_font.render(text, True, WHITE)
            screen.blit(surf, (x, y))

        # Отрисовка кнопок и поля ввода
        width_up_btn.draw(screen)
        width_down_btn.draw(screen)
        height_up_btn.draw(screen)
        height_down_btn.draw(screen)
        char_btn.draw(screen)
        name_input.draw(screen)
        save_btn.draw(screen)
        back_btn.draw(screen)

        pygame.display.flip()
        clock.tick(60)

def main_menu(screen):
    """Отображает главное меню и обрабатывает события."""
    WIDTH, HEIGHT = screen.get_size()
    clock = pygame.time.Clock()

    # Фон
    try:
        bg_image = pygame.image.load("menu_bg.jpg").convert()
        bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))
    except FileNotFoundError:
        print("Фоновое изображение не найдено. Использую чёрный фон.")
        bg_image = None

    font_title = pygame.font.Font(None, 120)

    # Кнопки главного меню
    buttons = [
        Button("Играть", WIDTH // 2 - 200, 500, 400, 80,
               lambda: game.game_loop(screen)),
        Button("Настройки", WIDTH // 2 - 200, 620, 400, 80,
               lambda: options_menu(screen)),
        Button("Выйти", WIDTH // 2 - 200, 740, 400, 80, quit_action)
    ]

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            for btn in buttons:
                btn.handle_event(event)

        for btn in buttons:
            btn.update(mouse_pos)

        if bg_image:
            screen.blit(bg_image, (0, 0))
        else:
            screen.fill(BLACK)

        title_surf = font_title.render("LongTail", True, WHITE)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 200))
        screen.blit(title_surf, title_rect)

        for btn in buttons:
            btn.draw(screen)

        pygame.display.flip()
        clock.tick(60)
